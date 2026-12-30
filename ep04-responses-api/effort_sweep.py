import csv
import os
import statistics
import time

from openai import OpenAI

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
PRICE_IN, PRICE_OUT = 0.10, 0.50  # gpt-6-luna, $ per 1M tokens (pricing page, 2026-11-24)

POLICY = "TechTrapture Home policy (fake): covers sudden water leaks, fire and theft. Not covered: gradual leaks, mould, wear and tear. Deductible $500. Contents limit $20,000. Temporary housing up to $150 per night for 10 nights."

PROMPTS = {
    "triage-1": "Route this message to one queue (NEW_CLAIM, BILLING, OTHER), one word: 'Hi, a tree fell on my car this morning.'",
    "triage-2": "Route this message to one queue (NEW_CLAIM, BILLING, OTHER), one word: 'Why was I charged twice in October?'",
    "coverage-1": "A pipe burst under the sink and flooded the kitchen. Repair quote $2,350. Is it covered and what do we pay? Two sentences.",
    "coverage-2": "Black mould found behind the bathroom wall from a slow leak over months. Quote $4,100. Is it covered? Two sentences.",
    "multi-policy": "A fire in the garage destroyed a car (auto policy, $1,000 deductible, pays market value $14,800) and tools worth $3,200 (home contents). The family stayed in a hotel for 12 nights at $180. Work out what each policy pays, step by step, then a total.",
}
EFFORTS = ["low", "medium", "high", "xhigh"]
RUNS = 2


def timed_call(prompt, effort, max_tokens=8000):
    start, first_text, final = time.perf_counter(), None, None
    stream = client.responses.create(model=MODEL, input=[{"role": "developer", "content": POLICY}, {"role": "user", "content": prompt}],
                                     reasoning={"effort": effort}, max_output_tokens=max_tokens, store=False, stream=True)
    for event in stream:
        if event.type == "response.output_text.delta" and first_text is None:
            first_text = time.perf_counter()
        elif event.type in ("response.completed", "response.incomplete"):
            final = event.response
    total = time.perf_counter() - start
    u = final.usage
    return {"effort": effort, "status": final.status,
            "ttft_s": round((first_text or time.perf_counter()) - start, 2), "total_s": round(total, 2),
            "reasoning_tokens": u.output_tokens_details.reasoning_tokens, "output_tokens": u.output_tokens,
            "cost_usd": (u.input_tokens * PRICE_IN + u.output_tokens * PRICE_OUT) / 1_000_000}


rows = []
for name, prompt in PROMPTS.items():
    for effort in EFFORTS:
        for run in range(RUNS):
            row = {"prompt": name, "run": run + 1, **timed_call(prompt, effort)}
            rows.append(row)
            print(f"{name:13} {effort:7} run {run + 1}  {row['total_s']:6.2f} s  reasoning {row['reasoning_tokens']:5}  {row['status']}")

# One max-effort call on the hardest prompt, capped so it can't run away
row = {"prompt": "multi-policy", "run": 1, **timed_call(PROMPTS["multi-policy"], "max")}
rows.append(row)
print(f"{'multi-policy':13} {'max':7} run 1  {row['total_s']:6.2f} s  reasoning {row['reasoning_tokens']:5}  {row['status']}")

with open("effort_results.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"\n{'effort':7} {'first text':>11} {'total':>8} {'reasoning':>10} {'$ / 1,000':>10}")
for effort in EFFORTS + ["max"]:
    r = [x for x in rows if x["effort"] == effort]
    print(f"{effort:7} {statistics.median(x['ttft_s'] for x in r):9.2f} s {statistics.median(x['total_s'] for x in r):6.2f} s "
          f"{statistics.mean(x['reasoning_tokens'] for x in r):10.0f} {1000 * statistics.mean(x['cost_usd'] for x in r):10.2f}")
mp = {e: statistics.median(x["total_s"] for x in rows if x["prompt"] == "multi-policy" and x["effort"] == e) for e in EFFORTS + ["max"]}
print("max ran on multi-policy only. multi-policy median total: " + ", ".join(f"{e} {t:.1f} s" for e, t in mp.items()))
print(f"\n== DONE == {len(rows)} calls, ${sum(x['cost_usd'] for x in rows):.4f} total, saved effort_results.csv")
