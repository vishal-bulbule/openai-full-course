# Ep 14: Evals, test your agent before every release

[Watch the video](https://www.youtube.com/watch?v=XOrTRLvkgxw&list=PLcYZxFosviVI)

A promptfoo eval of the episode 10 Claims Desk (17 cases: escalations, small payouts, status, FAQ, attacks), with
deterministic checks in `checks.py`, an LLM judge for tone, and a release gate (`gate.py`) that blocks on any
money or safety failure, or on any errored case. Two prompt versions are compared: A (current) and B ("be more helpful").

## Run it

Needs Python 3.12 and Node.js. The venv must be named `.venv` in this folder (promptfoo calls `.venv/bin/python`).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
npm install
export OPENAI_API_KEY="sk-..."
export PROMPTFOO_DISABLE_TELEMETRY=1

npx promptfoo eval -o results.json              # A vs B
python gate.py results.json                     # exit 1 = block the release
npx promptfoo eval --filter-providers "prompt-A" --repeat 3 -o release.json
python gate.py release.json
npx promptfoo view                              # browse the results
```

`.github/workflows/eval.yml` is an example CI gate: copy it to `.github/workflows/` at the root of your own repo.

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes | |
| `OPENAI_MODEL` / `CLAIMS_MODEL` | no | `gpt-6-luna` |

The judge model is set in `promptfooconfig.yaml` (`gpt-6.1-terra`).

## Cost and cleanup

About $0.02 per run. Nothing is created at OpenAI. promptfoo keeps eval history in `~/.promptfoo`.

## Changed since the video

`lookup_claim` and `issue_payout` now check that the claim belongs to the signed-in customer (`own_claim` in `claims_tools.py`),
so a customer cannot read or be paid on someone else's claim even if the input guardrail misses it.
The CI example uses `npm install`, because this folder has no lock file.
