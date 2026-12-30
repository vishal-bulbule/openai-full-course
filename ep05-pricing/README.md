# Ep 6: Pricing, tokens, rate limits and spend limits

[Watch the video](https://www.youtube.com/watch?v=3-cSuOTJYw0&list=PLcYZxFosviVI)

| File | What it does |
|---|---|
| `claim.py` | The triage request every other script prices |
| `count_tokens.py` | Counts tokens before you send; `--paste` shows the long-context guard |
| `cost.py` | Makes one call and prices its real usage on four models |
| `headers.py` | Prints the `x-ratelimit-*` headers of one response |
| `retry.py` | Retries rate limits, never spend or credit errors. Runs against a fake OpenAI, no key needed |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python count_tokens.py
python count_tokens.py --paste
python cost.py
python headers.py
python retry.py                 # no API calls
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes, except for `retry.py` | |

The model is fixed to `gpt-6-luna` in these scripts. The prices in `cost.py` are
the ones from the pricing page when the video was made.

## Cost and cleanup

Under $0.001. The `--paste` count sends about 390K tokens to the token-count
endpoint; no model call is made. Nothing to clean up. The spend limit itself
is set in the dashboard (Settings, Limits), as shown in the video.
