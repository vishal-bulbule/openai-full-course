# Ep 8: Function calling, connect the model to your own API

[Watch the video](https://www.youtube.com/watch?v=38MNPj2o37c&list=PLcYZxFosviVI)

The model proposes a tool call, your code runs it against a mock claims API,
and the result goes back by `call_id`. Writes use an idempotency key, so a retry
never files the same claim twice.

| File | What it does |
|---|---|
| `claims_api.py` | A mock claims API (FastAPI, in memory) on port 8077 |
| `tools.py` | The two tool definitions, in strict mode |
| `agent_loop.py` | The function-calling loop, capped at 5 steps |

## Run it

Two terminals, both with the venv active:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

# terminal 1
python claims_api.py

# terminal 2
python agent_loop.py "What is the status of claim CLM-1002?"
python agent_loop.py "File a water damage claim for 1800 dollars, my kitchen pipe burst yesterday"
python agent_loop.py --lose-reply "File a theft claim for 900 dollars, my bike was stolen"           # retry, same key: one claim
python agent_loop.py --naive --lose-reply "File a theft claim for 900 dollars, my bike was stolen"   # new key per retry: two claims
python agent_loop.py --read-only "File a theft claim for 900 dollars"                               # only lookup_claim allowed
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |

## Cost and cleanup

Under $0.001 per run. Stop the API with Ctrl+C; its data lives in memory only.
