# Ep 13: OpenAI Agents API, host or self-host your agents

[Watch the video](https://www.youtube.com/watch?v=EdPHl0IQRdU&list=PLcYZxFosviVI)

A nightly claims summary run by OpenAI in a hosted sandbox (Agents API, beta),
then scheduled, then watched by a verified webhook. The last script does the
same job self-hosted with the Agents SDK, so you can compare.

| File | What it does |
|---|---|
| `make_claims.py` | Writes `claims_today.csv` (40 synthetic claims) |
| `nightly_summary.py` | Runs the job in a hosted sandbox with network off and a spend limit; saves the session id |
| `get_artifact.py` | Downloads `summary.md` from the session's artifacts |
| `schedule.py` | Creates a weekday 7 AM automation, pauses it, and runs it once by hand |
| `webhook.py` | Webhook receiver on port 8012: verify the signature, queue, answer fast; a worker checks the real result |
| `send_test_event.py` | Sends the receiver one signed event and one forged event |
| `self_hosted_equivalent.py` | The same job with the Agents SDK in your own process |
| `cleanup.py` | Deletes automations and sessions by id |

## Run it

Your OpenAI organization needs access to the Agents API beta.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python make_claims.py
python nightly_summary.py
python get_artifact.py
python schedule.py
python self_hosted_equivalent.py
```

Webhook test, two terminals. For a local test any `whsec_` secret works; for real
events use the signing secret from the dashboard webhook settings.

```bash
export OPENAI_WEBHOOK_SECRET="whsec_$(openssl rand -base64 32)"   # same value in both terminals

# terminal 1
python webhook.py

# terminal 2
python send_test_event.py     # signed -> 200, forged -> 400
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |
| `OPENAI_WEBHOOK_SECRET` | for the webhook scripts | |

## Cost and cleanup

A hosted run is a few cents of tokens (the hosted harness sends a large, mostly
cached prompt) plus the sandbox fee; `spend_control` stops a session at 25 cents.
The self-hosted run is about $0.0004 and has no sandbox fee.

Agents API sessions, artifacts and automations are kept until you delete them.
`schedule.py` leaves a paused automation behind. Delete everything with the ids
the scripts printed:

```bash
python cleanup.py auto_... sess_... sess_...
```
