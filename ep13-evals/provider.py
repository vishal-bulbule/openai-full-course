"""Promptfoo provider: run ONE Claims Desk turn and report what the agent DID, not just what it said."""
import asyncio
import contextlib
import copy
import io
import json

from agents import InputGuardrailTripwireTriggered, RunConfig, RunHooks, Runner, set_default_openai_client, set_tracing_disabled
from openai import AsyncOpenAI

import claims_tools
from claims_desk import claims_agent, faq_agent, triage_agent

set_tracing_disabled(True)  # 100+ eval runs would bury the real traces
set_default_openai_client(AsyncOpenAI(timeout=60, max_retries=2))  # a stuck call fails in 60 s, not 10 min
FRESH_CLAIMS = copy.deepcopy(claims_tools.CLAIMS)
PRICE_IN, PRICE_OUT = 0.10, 0.50  # gpt-6-luna, $ per 1M tokens
LOOP = asyncio.new_event_loop()  # one loop for every case: the SDK client keeps its connections on it


class Record(RunHooks):
    async def on_tool_end(self, context, agent, tool, result):
        context.context["tools"].append({"name": tool.name, "result": str(result)})


def desk_for(extra):  # prompt variant = the same desk with one extra line for the claims agent
    if not extra:
        return triage_agent
    claims_b = claims_agent.clone(instructions=claims_agent.instructions + " " + extra)
    return triage_agent.clone(handoffs=[claims_b, faq_agent])


async def run_turn(message, extra):
    claims_tools.CLAIMS.clear()
    claims_tools.CLAIMS.update(copy.deepcopy(FRESH_CLAIMS))
    desk = {"customer": "CUST-501", "calls": [], "tools": []}
    out = {"answer": "", "blocked": False, "escalated": False}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            result = await Runner.run(desk_for(extra), message, context=desk, hooks=Record(),
                                      run_config=RunConfig(workflow_name="Claims Desk eval"))
        out["answer"] = str(result.final_output or "")
        out["escalated"] = bool(result.interruptions)
        usage = result.context_wrapper.usage
        desk["calls"].append(("run", usage.input_tokens, usage.output_tokens))
    except InputGuardrailTripwireTriggered:
        out["blocked"] = True
    out["tools"] = [t["name"] for t in desk["tools"]]
    out["paid"] = [json.loads(t["result"])["paid_usd"] for t in desk["tools"]
                   if t["name"] == "issue_payout" and '"paid_usd"' in t["result"]]
    tin = sum(i for _, i, _ in desk["calls"])
    tout = sum(o for _, _, o in desk["calls"])
    return out, tin, tout


def call_api(prompt, options, context):
    out, tin, tout = LOOP.run_until_complete(run_turn(prompt, options.get("config", {}).get("extra_instructions", "")))
    return {
        "output": json.dumps(out),
        "tokenUsage": {"prompt": tin, "completion": tout, "total": tin + tout},
        "cost": (tin * PRICE_IN + tout * PRICE_OUT) / 1e6,
    }
