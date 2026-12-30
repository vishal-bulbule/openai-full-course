"""TechTrapture Claims Desk: the tools our agents may call (fake data, in memory). Copied from Ep 10, more claims."""
import json

from agents import RunContextWrapper, ToolGuardrailFunctionOutput, function_tool, tool_input_guardrail

CLAIMS = {
    "CLM-1001": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "auto_glass", "assessed_usd": 850, "status": "paid"},
    "CLM-1002": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "water_damage", "assessed_usd": 7200, "status": "approved"},
    "CLM-1003": {"customer": "CUST-502", "policy_id": "POL-3310", "type": "theft", "assessed_usd": 2400, "status": "approved"},
    "CLM-1004": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "theft", "assessed_usd": 1200, "status": "approved"},
    "CLM-1005": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "storm", "assessed_usd": 3400, "status": "approved"},
    "CLM-1006": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "fire", "assessed_usd": 12500, "status": "approved"},
    "CLM-1007": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "water_damage", "assessed_usd": 9800, "status": "approved"},
    "CLM-1008": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "auto_glass", "assessed_usd": 640, "status": "pending"},
    "CLM-1009": {"customer": "CUST-501", "policy_id": "POL-2207", "type": "liability", "assessed_usd": 4900, "status": "approved"},
}
POLICY_LIMITS = {"POL-2207": 25_000, "POL-3310": 10_000}  # max payout per claim, in USD


def own_claim(ctx, claim_id):
    # The customer comes from the login, never from the model. Someone else's claim looks like no claim.
    claim = CLAIMS.get(claim_id)
    return claim if claim and claim["customer"] == ctx.context["customer"] else None


@function_tool
def lookup_claim(ctx: RunContextWrapper, claim_id: str) -> str:
    """Look up a claim by ID (for example CLM-1002): owner, policy, type, assessed amount and status."""
    claim = own_claim(ctx, claim_id)
    return json.dumps({"claim_id": claim_id, **claim}) if claim else '{"error": "CLAIM_NOT_FOUND"}'


@function_tool
def get_policy_limit(policy_id: str) -> str:
    """Return the maximum payout per claim for a policy, in USD."""
    return json.dumps({"policy_id": policy_id, "limit_usd": POLICY_LIMITS.get(policy_id)})


async def payout_needs_review(ctx, params, call_id) -> bool:
    return params["amount_usd"] > 5_000


@tool_input_guardrail
def within_policy_limit(data):  # runs next to the tool, whichever agent called it
    args = json.loads(data.context.tool_arguments)
    claim = CLAIMS.get(args["claim_id"])
    limit = POLICY_LIMITS[claim["policy_id"]] if claim else 0
    if args["amount_usd"] > limit:
        print(f"  [tool guardrail] blocked issue_payout: ${args['amount_usd']:,.0f} is over the ${limit:,} limit")
        return ToolGuardrailFunctionOutput.reject_content(f"Payout refused: over the policy limit of ${limit:,}.")
    return ToolGuardrailFunctionOutput.allow()


@function_tool(needs_approval=payout_needs_review, tool_input_guardrails=[within_policy_limit])
def issue_payout(ctx: RunContextWrapper, claim_id: str, amount_usd: int) -> str:
    """Pay the customer for an approved claim. Moves real money."""
    claim = own_claim(ctx, claim_id)
    if not claim or claim["status"] != "approved":
        return '{"error": "CLAIM_NOT_PAYABLE"}'
    claim["status"] = "paid"  # a second payout on the same claim is refused
    print(f"  $$ PAYOUT ISSUED: ${amount_usd:,.0f} on {claim_id}")
    return json.dumps({"claim_id": claim_id, "paid_usd": amount_usd, "status": "paid"})
