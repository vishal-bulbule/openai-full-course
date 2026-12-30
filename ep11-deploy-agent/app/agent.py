"""TechTrapture Claims Desk agent: one agent, one read-only tool (FAKE data)."""
import os

from agents import Agent, function_tool

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

CLAIMS = {
    "CLM-1042": {"policy": "POL-7781", "status": "in review", "amount_usd": 1850, "note": "Rear bumper damage."},
    "CLM-1043": {"policy": "POL-2290", "status": "approved", "amount_usd": 640, "note": "Windshield chip repaired."},
}


def lookup_claim(claim_id: str) -> dict:
    """Look up one claim by its ID, for example CLM-1042."""
    return CLAIMS.get(claim_id.upper(), {"error": f"claim {claim_id} not found"})


claims_agent = Agent(
    name="Claims Desk",
    model=MODEL,
    instructions="You help customers with insurance claims. Look the claim up before answering. "
    "Answer in two short sentences.",
    tools=[function_tool(lookup_claim)],
)
