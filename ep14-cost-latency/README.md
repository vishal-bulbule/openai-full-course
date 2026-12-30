# Ep 15: Reduce OpenAI API cost, caching, routing, Fast, Batch and background

[Watch the video](https://www.youtube.com/watch?v=kI7O-rtoKk8&list=PLcYZxFosviVI)

The same 20 synthetic Claims Desk requests (`traffic.py`) run in five modes, each checked by a small quality gate,
then summarised side by side.

| File | What it does |
|---|---|
| `claims_policy.md`, `prompt.py` | The ~1,800-token handbook; a cache-breaking prompt and a cache-friendly one |
| `run.py` | `baseline`, `cache`, `small`, `route` or `fast` mode; writes `results/<mode>.json` |
| `router.py` | Rules-first model router (unsure goes to the big model) |
| `report.py` | Cost per 1,000, cache hit rate, latency p50/p95 and gate per mode |
| `batch_submit.py` | Batch API job at half price: `submit`, `status`, `fetch` |
| `background.py` | Background mode with a discounted 8h window: `submit`, `check` |
| `prices.py` | Prices used for the cost math (check the current pricing page) |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python run.py baseline
python run.py cache
python run.py small
python run.py route
python run.py fast 6
python report.py

python batch_submit.py submit      # then later: status, fetch
python background.py submit        # then later: check
```

## Environment variables

| Variable | Needed |
|---|---|
| `OPENAI_API_KEY` | yes |

Models are set in `prices.py` (`gpt-6-luna` small, `gpt-6.2-sol` big).

## Cost and cleanup

About $0.15 for all modes (baseline is most of it). Batch and background jobs can take hours. Responses from
`run.py` are stored by default for 30 days. Delete the batch input file with
`client.files.delete("file-...")` (id in `batch.json`) and the local `results/` folder when you are done.
