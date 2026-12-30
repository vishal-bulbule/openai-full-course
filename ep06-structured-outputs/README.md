# Ep 7: Structured outputs, reliable JSON with Pydantic

[Watch the video](https://www.youtube.com/watch?v=MI-hD1e-mlI&list=PLcYZxFosviVI)

Invoice PDFs go in, a validated `Invoice` object comes out. Every outcome is
routed (`PAY`, `HUMAN`, `RETRY`); nothing defaults to paying.

| File | What it does |
|---|---|
| `make_invoices.py` | Writes four synthetic invoices and one policy letter to `invoices/` |
| `schema.py` | The Pydantic schema, with an `is_invoice` exit, plus the business rules |
| `extract.py` | Extracts and routes the PDFs |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python make_invoices.py
python extract.py one        # one invoice as JSON
python extract.py all        # every PDF, routed
python extract.py no-exit    # the letter through a schema with no exit: the model must invent values
python extract.py tiny       # max_output_tokens=16: an incomplete response
python extract.py detail     # input tokens at detail low vs high
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |

## Cost and cleanup

Under $0.01 for all modes. Calls use `store=False`, so nothing is kept at
OpenAI. Delete the local `invoices/` folder when you are done.
