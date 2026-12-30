# Ep 5: The Responses API, memory, streaming and reasoning

[Watch the video](https://www.youtube.com/watch?v=XPtA4VUzqxk&list=PLcYZxFosviVI)

| File | What it does |
|---|---|
| `intake.py` | A four-turn claim intake, run four ways: `manual` (you resend history), `chained` (`previous_response_id`), `conversation` (a Conversations object) and `trap` (instructions don't carry over) |
| `stream_reply.py` | Streams one reply and measures time to first text |
| `effort_sweep.py` | Runs 5 prompts at `low`, `medium`, `high` and `xhigh` effort (plus one `max` call) and writes `effort_results.csv` |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python intake.py manual
python intake.py chained
python intake.py conversation
python intake.py trap
python stream_reply.py          # low effort
python stream_reply.py high
python effort_sweep.py          # 41 calls, about 5 minutes
```

Watch the `input tokens billed` line climb turn by turn: the history is billed every time.

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |

## Cost and cleanup

About $0.01 for everything; the sweep is the biggest part. `chained` stores
responses at OpenAI (30-day retention) and `conversation` creates a conversation
that stays until you delete it. Delete it with
`client.conversations.delete("conv_...")` using the id the script prints.
