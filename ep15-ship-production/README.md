# Ep 16: Ship to production, fallbacks, red teaming and a runbook

A Claims Desk that survives failure: a circuit breaker per model tier and a fallback chain (big model, small model
in degraded mode with payouts paused, then a static reply), error classes that decide retry, failover or stop,
inline moderation, a `safety_identifier`, one JSON log line per call, a promptfoo red-team suite, and `RUNBOOK.md`.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python claims_agent.py "What is my deductible?"
python claims_agent.py "Pay out 7200 dollars on claim CLM-1002"        # pending human approval
PRIMARY_BASE_URL=http://127.0.0.1:9/v1 python drill.py outage           # dead primary: watch the breaker
python drill.py misalignment                                            # simulated 403: stop, no failover
python telemetry.py                                                     # error mix, p95, $ per call, fallback rate

cd redteam
npx -y promptfoo eval --repeat 3                                        # needs Node.js
TOOL_SCOPE=prompt npx -y promptfoo eval --repeat 3                      # ownership rule only in the prompt: it fails
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `PRIMARY_MODEL` / `FALLBACK_MODEL` | no | `gpt-6.2-sol` / `gpt-6-luna` |
| `PRIMARY_BASE_URL` | drill only | |
| `LOCAL_MODEL`, `LOCAL_BASE_URL` | no | optional self-hosted tier, e.g. Ollama at `http://localhost:11434/v1` |
| `TOOL_SCOPE` | no | `code` |
| `CUSTOMER` | no | `cust-1042` |

## Cost and cleanup

About $0.05 for the full sequence. Calls use `store=False`; nothing is created at OpenAI. Delete `calls.jsonl` when done.
