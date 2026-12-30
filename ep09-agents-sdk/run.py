"""TechTrapture Claims Desk: one customer turn. Payouts over $5,000 pause for a human."""
import asyncio
import sys
import uuid
from pathlib import Path

from agents import InputGuardrailTripwireTriggered, RunConfig, RunHooks, Runner, RunState, ToolExecutionConfig

from claims_desk import triage_agent

PRICE = {"gpt-6-luna": (0.10, 0.50), "gpt-6.2-sol": (2.00, 10.00)}  # $ per 1M tokens: input, output
APPROVALS = Path("approvals")  # server-side storage: the reviewer only ever gets the opaque ID
CONFIG = RunConfig(
    workflow_name="TechTrapture Claims Desk",
    tool_execution=ToolExecutionConfig(pre_approval_tool_input_guardrails=True),  # check limits before asking a human
)


class Narrate(RunHooks):
    async def on_agent_start(self, context, agent):
        print(f"[agent] {agent.name} ({agent.model})")

    async def on_handoff(self, context, from_agent, to_agent):
        print(f"[handoff] {from_agent.name} -> {to_agent.name}")

    async def on_tool_start(self, context, agent, tool):
        print(f"[tool] {tool.name}")

    async def on_llm_end(self, context, agent, response):
        context.context["calls"].append((agent.model, response.usage.input_tokens, response.usage.output_tokens))


async def review(approval_id, desk):  # the reviewer's side: load by ID, decide, resume the SAME run
    state = await RunState.from_string(triage_agent, (APPROVALS / f"{approval_id}.json").read_text(), context_override=desk)
    for item in state.get_interruptions():
        print(f"\n== APPROVAL {approval_id}: {item.name} {item.arguments} ==")
        if input("Approve this payout? [y/N] ").strip().lower() == "y":
            state.approve(item)
        else:
            state.reject(item)
    return await Runner.run(triage_agent, state, hooks=Narrate(), run_config=CONFIG)


def print_cost(desk):
    total = 0
    for model in sorted({m for m, _, _ in desk["calls"]}):
        calls = [(i, o) for m, i, o in desk["calls"] if m == model]
        p_in, p_out = PRICE.get(model, PRICE["gpt-6-luna"])
        cost = sum(i / 1e6 * p_in + o / 1e6 * p_out for i, o in calls)
        total += cost
        print(f"  {model:<12} {len(calls)} calls  ${cost:.5f}")
    print(f"  total               ${total:.5f}  (${total * 1000:.2f} per 1,000 requests)")


async def main(message):
    desk = {"customer": "CUST-501", "calls": []}
    try:
        result = await Runner.run(triage_agent, message, context=desk, hooks=Narrate(), run_config=CONFIG)
        while result.interruptions:  # a paused run, not a new turn
            approval_id = f"apr-{uuid.uuid4().hex[:8]}"
            APPROVALS.mkdir(exist_ok=True)
            (APPROVALS / f"{approval_id}.json").write_text(result.to_state().to_string())
            print(f"[paused] state saved as {approval_id}")
            result = await review(approval_id, desk)
        print(f"\n[answer] {result.final_output}")
    except InputGuardrailTripwireTriggered:
        print("\n[blocked] scope_guard tripped: request refused")
    print("\ncost:")
    print_cost(desk)
    print("== DONE ==")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:])))
