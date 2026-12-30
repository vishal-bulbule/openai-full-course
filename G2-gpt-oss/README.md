# Bonus 2: gpt-oss on Google Cloud as a fallback

Managed `gpt-oss-120b` on Google Cloud (pay per token, no endpoint to deploy), called with the same OpenAI SDK. It
becomes the fallback behind OpenAI, with a circuit breaker, degraded mode (no payouts), a log-based metric and an alert.

| File | What it does |
|---|---|
| `gcp_token.py` | Short-lived token from Application Default Credentials (no API key) |
| `maas_call.py` | One question to gpt-oss |
| `latency.py` | 20 questions: p50/p95 latency and cost per 1,000 |
| `fallback.py` | OpenAI first, gpt-oss second, a static reply last; one JSON log line per answer |
| `log_metric.sh`, `alert.json` | The log-based metric and alert policy |
| `teardown.sh` | Prints the delete commands |

## Run it

```bash
export GOOGLE_CLOUD_PROJECT=your-project PROJECT_ID=your-project
gcloud auth application-default login
gcloud services enable aiplatform.googleapis.com

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python maas_call.py
python latency.py
python fallback.py                              # primary up
PRIMARY_DOWN=1 LOG_TO_GCP=1 python fallback.py  # primary down: gpt-oss answers, logs go to Cloud Logging
bash log_metric.sh
gcloud alpha monitoring policies create --project $PROJECT_ID --policy-from-file=alert.json
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `GOOGLE_CLOUD_PROJECT` | yes | |
| `PROJECT_ID` | for the shell scripts | |
| `OPENAI_API_KEY` | for `fallback.py` | |
| `PRIMARY_DOWN` | no | off; `1` points the primary at a dead address |
| `LOG_TO_GCP` | no | off; `1` also writes log entries to Cloud Logging |

## Cost and cleanup

About $0.05 per 1,000 gpt-oss requests and $0 when idle. Run `bash teardown.sh` and then the commands it prints
(alert policy first, then the metric).
