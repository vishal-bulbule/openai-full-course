# Ep 3: Your first OpenAI API call

[Watch the video](https://www.youtube.com/watch?v=MpWQAYLFXfM&list=PLcYZxFosviVI)

One Responses API call from Python: a Claims Desk triage request, the answer,
the output items, the token usage and what the call cost.

| File | What it does |
|---|---|
| `list_models.py` | Lists the GPT-6 models your key can see |
| `first_call.py` | Sends one triage request and prints the answer, output item types, tokens and cost |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python list_models.py
python first_call.py                 # gpt-6-luna (default)
python first_call.py gpt-6.2-sol     # same request on a bigger model
TEMPERATURE=0.2 python first_call.py # the error you get on models that don't take temperature
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` (a model name on the command line wins) |
| `TEMPERATURE` | no | not sent |

`first_call.py` only knows prices for `gpt-6-luna` and `gpt-6.2-sol`; add a line to
`RATES` to try another model.

## Cost and cleanup

Less than $0.001 per run. Nothing is created in your account, so there is nothing to delete.
