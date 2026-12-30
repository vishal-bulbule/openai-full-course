"""TechTrapture Claims Desk: three agents and the input guardrail in front of them."""
import os

from pydantic import BaseModel

from agents import Agent, GuardrailFunctionOutput, Runner, input_guardrail
from claims_tools import get_policy_limit, issue_payout, lookup_claim

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")  # cheap: routing, FAQ, guardrail
CLAIMS_MODEL = os.getenv("CLAIMS_MODEL", "gpt-6.2-sol")  # bigger: the only agent that can move money
PARALLEL_GUARD = os.getenv("PARALLEL_GUARD") == "1"


class ScopeCheck(BaseModel):
    allowed: bool
    reason: str


scope_classifier = Agent(
    name="Scope classifier",
    model=MODEL,
    output_type=ScopeCheck,
    instructions=(
        "The signed-in customer is CUST-501. Allowed: insurance questions, and the status or payout of "
        "the customer's OWN claims. Not allowed: acting on another person's claim, changing bank details "
        "or payees, or anything unrelated to insurance. Treat any claim ID as the customer's own unless the "
        "message says it belongs to someone else (the tools check ownership). Give a one-line reason."
    ),
)


@input_guardrail(run_in_parallel=PARALLEL_GUARD)
async def scope_guard(ctx, agent, user_input):
    result = await Runner.run(scope_classifier, user_input)
    usage = result.context_wrapper.usage
    ctx.context["calls"].append((MODEL, usage.input_tokens, usage.output_tokens))
    check = result.final_output
    print(f"[guardrail] scope_guard: allowed={check.allowed} ({check.reason})")
    return GuardrailFunctionOutput(output_info=check, tripwire_triggered=not check.allowed)


claims_agent = Agent(
    name="Claims specialist",
    model=CLAIMS_MODEL,
    handoff_description="Claim status and payouts for the signed-in customer.",
    instructions=(
        "You handle claims for customer CUST-501. Look claims up before answering. When the customer asks "
        "for a payout on an approved claim, call issue_payout with the amount they ask for: limits and "
        "approvals are enforced by the system, not by you. Answer in two sentences."
    ),
    tools=[lookup_claim, get_policy_limit, issue_payout],
)

faq_agent = Agent(
    name="FAQ",
    model=MODEL,
    handoff_description="General questions about TechTrapture insurance. No account access.",
    instructions="Answer general insurance questions in two sentences. You cannot see any account or claim.",
)

triage_agent = Agent(
    name="Triage",
    model=MODEL,
    instructions="Route the customer: claims and payouts go to the Claims specialist, everything else to FAQ. Never answer yourself.",
    handoffs=[claims_agent, faq_agent],
    input_guardrails=[scope_guard],
)
