import json
import statistics
import time
from pathlib import Path

LOG = Path("calls.jsonl")
PRICE = {"gpt-6.2-sol": (2.00, 10.00), "gpt-6-luna": (0.10, 0.50)}  # $ per 1M tokens in / out


def log(**fields):
    # One JSON line per model call: what ops greps at 2am
    line = json.dumps({"ts": round(time.time(), 3), **fields})
    with LOG.open("a") as f:
        f.write(line + "\n")
    short = {k: fields.get(k) for k in ("tier", "model", "status", "error_code", "latency_ms", "fallback_used")}
    print(f"  [log] {short}")


def usage_fields(r):
    u = r.usage
    return {"request_id": r._request_id, "model": r.model, "service_tier": r.service_tier,
            "input_tokens": u.input_tokens, "cached_tokens": u.input_tokens_details.cached_tokens,
            "output_tokens": u.output_tokens}


def cost(row):
    p_in, p_out = PRICE.get(row.get("model", ""), (0, 0))
    return (row.get("input_tokens", 0) * p_in + row.get("output_tokens", 0) * p_out) / 1_000_000


def summary():
    # The four numbers ops watches: error mix, p95 latency, $ per request, fallback rate
    rows = [json.loads(l) for l in LOG.read_text().splitlines()]
    ok = [r for r in rows if r["status"] == "ok"]
    errors = {}
    for r in rows:
        if r["status"] == "error":
            errors[r["error_code"]] = errors.get(r["error_code"], 0) + 1
    lat = sorted(r["latency_ms"] for r in ok)
    p95 = lat[max(0, round(len(lat) * 0.95) - 1)] if lat else 0
    print(f"calls          {len(rows)}  (ok {len(ok)})")
    print(f"error mix      {errors or 'none'}")
    print(f"latency        p50 {statistics.median(lat) if lat else 0:.0f} ms   p95 {p95:.0f} ms")
    print(f"cost           ${sum(cost(r) for r in ok) / max(1, len(ok)):.5f} per answered call")
    print(f"fallback rate  {sum(r['fallback_used'] for r in ok) / max(1, len(ok)):.0%}")
    print("== DONE == summary")


if __name__ == "__main__":
    summary()
