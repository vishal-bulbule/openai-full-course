import json
import re
import statistics
import sys
import time
from pathlib import Path

from openai import OpenAI

from prices import BIG, SMALL, cost
from prompt import broken_prompt, cached_prompt
from traffic import make_traffic

client = OpenAI()
MODE = sys.argv[1] if len(sys.argv) > 1 else "baseline"   # baseline | cache | small | route | fast
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20


def ask(model, messages, tier="default", compare_to=None):
    extra = {"prompt_cache_options": {"comparison_response_id": compare_to}} if compare_to else {}
    t0 = time.perf_counter()
    ttft = None
    stream = client.responses.create(
        model=model, input=messages, stream=True,
        reasoning={"effort": "low"}, text={"verbosity": "low"}, max_output_tokens=400,
        service_tier=tier, **extra,
    )
    for event in stream:
        if event.type == "response.output_text.delta" and ttft is None:
            ttft = time.perf_counter() - t0          # time to first token: what the user feels
        if event.type in ("response.completed", "response.incomplete"):
            r = event.response
    return r, ttft or 0.0, time.perf_counter() - t0


def p95(xs):
    return sorted(xs)[max(0, round(0.95 * len(xs)) - 1)]


rows, first_id = [], None
for q in make_traffic(N):
    if MODE == "baseline":
        model, messages, tier = BIG, broken_prompt(q["text"]), "default"
    elif MODE == "cache":
        model, messages, tier = BIG, cached_prompt(q["text"]), "default"
    elif MODE == "small":  # everything on the smallest model: the gate decides if that is safe
        model, messages, tier = SMALL, cached_prompt(q["text"]), "default"
    elif MODE == "route":
        from router import route
        model, messages, tier = route(q["text"])[0], cached_prompt(q["text"]), "default"
    else:  # fast: same cached prompt, pay for Fast mode
        model, messages, tier = BIG, cached_prompt(q["text"]), "fast"
    r, ttft, e2e = ask(model, messages, tier, compare_to=first_id if q["id"] == 2 else None)
    first_id = first_id or r.id
    u = r.usage
    written = u.input_tokens_details.cache_write_tokens or 0
    ok = bool(re.search(q["expect"], r.output_text))
    row = {"id": q["id"], "kind": q["kind"], "model": model, "tier": r.service_tier,
           "input": u.input_tokens, "cached": u.input_tokens_details.cached_tokens, "written": written,
           "output": u.output_tokens, "ttft": ttft, "e2e": e2e, "pass": ok,
           "cost": cost(model, u.input_tokens, u.input_tokens_details.cached_tokens, written, u.output_tokens,
                        "fast" if tier == "fast" else "default")}
    rows.append(row)
    print(f"#{q['id']:02} {q['kind']:7} {model:11} in {row['input']:5} cached {row['cached']:5} "
          f"write {written:5} out {row['output']:4}  ttft {ttft:4.2f}s  e2e {e2e:4.2f}s  "
          f"{'PASS' if ok else 'FAIL'}  tier={r.service_tier}")
    if q["id"] == 2 and r.prompt_cache_diagnostics:
        print(f"    cache diagnostics vs #01: {r.prompt_cache_diagnostics.model_dump(exclude_none=True)}")

Path("results").mkdir(exist_ok=True)
Path(f"results/{MODE}.json").write_text(json.dumps(rows, indent=1))
total = sum(r["cost"] for r in rows)
hit = sum(r["cached"] for r in rows) / max(1, sum(r["input"] for r in rows))
passed = sum(r["pass"] for r in rows)
print(f"\n{MODE}: {len(rows)} requests  ${total:.4f}  = ${total / len(rows) * 1000:.2f} per 1,000  "
      f"cache hit {hit:.0%}  gate {passed}/{len(rows)}")
print(f"ttft p50 {statistics.median(r['ttft'] for r in rows):.2f}s p95 {p95([r['ttft'] for r in rows]):.2f}s  "
      f"e2e p50 {statistics.median(r['e2e'] for r in rows):.2f}s p95 {p95([r['e2e'] for r in rows]):.2f}s")
print(f"== DONE == {MODE}")
