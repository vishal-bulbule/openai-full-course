# Ep 9: File search, vector store RAG with citations

[Watch the video](https://www.youtube.com/watch?v=pSIOXFDewRI&list=PLcYZxFosviVI)

Three fictional policy PDFs go into an OpenAI vector store with metadata. The
answer script uses the `file_search` tool and follows one rule: no citation,
no answer.

| File | What it does |
|---|---|
| `make_pdfs.py` | Writes three fictional policies (auto v1, auto v2, home v1) to `policies/` |
| `setup_store.py` | Creates the vector store, uploads the PDFs with attributes, saves the id in `store.txt` |
| `ask.py` | Answers a question with citations and shows the retrieved chunks |
| `cleanup.py` | Deletes the vector store and its files |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python make_pdfs.py
python setup_store.py
python ask.py "What is my collision deductible?"
python ask.py "What is my collision deductible?" --version 2     # filter on the version attribute
python ask.py "Do you cover pet insurance?" --threshold 0.5       # nothing relevant: escalate to a human
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |
| `STORE_NAME` | no | `claims-policies` |

## Cost and cleanup

About $0.003 per question (tokens plus $2.50 per 1,000 searches). Storage is
free for the first 1 GB, and the store expires after 7 days of no use. To delete
it now:

```bash
python cleanup.py
```
