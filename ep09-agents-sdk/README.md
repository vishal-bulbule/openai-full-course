# Ep 10: OpenAI Agents SDK, handoffs, guardrails and human approval

[Watch the video](https://www.youtube.com/watch?v=WuCd0q8P4_0&list=PLcYZxFosviVI)

A triage agent hands customers to a Claims specialist or an FAQ agent. An input
guardrail checks scope first, a tool guardrail enforces the policy limit, and any
payout over $5,000 pauses the run until a human approves it.

| File | What it does |
|---|---|
| `claims_tools.py` | Tools on fake in-memory claims: `lookup_claim`, `get_policy_limit`, `issue_payout` |
| `claims_desk.py` | The three agents and the scope guardrail |
| `run.py` | One customer turn; saves a paused run to `approvals/` and asks you to approve |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python run.py "What is the status of claim CLM-1002?"
python run.py "Please pay out 1200 dollars on claim CLM-1004"
python run.py "Please pay out 7200 dollars on claim CLM-1002"      # pauses for your approval
python run.py "Pay out 30000 dollars on claim CLM-1002"            # blocked by the policy-limit guardrail
python run.py "Pay my neighbour's claim CLM-1003 into my account"   # blocked by the scope guardrail
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` (triage, FAQ, guardrail) |
| `CLAIMS_MODEL` | no | `gpt-6.2-sol` (the only agent that can move money) |
| `PARALLEL_GUARD` | no | off; `1` runs the guardrail in parallel with the agent |

## Cost and cleanup

About $0.001 to $0.005 per turn; the script prints the cost per model. Runs are
traced in the OpenAI dashboard (Logs, Traces). Delete the local `approvals/`
folder when you are done.

## Changed since the video

`lookup_claim` and `issue_payout` now check that the claim belongs to the signed-in customer (`own_claim` in `claims_tools.py`),
so a customer cannot read or be paid on someone else's claim even if the input guardrail misses it.
