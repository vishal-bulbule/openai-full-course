import json
import statistics
from pathlib import Path

rows = {m: json.loads(Path(f"results/{m}.json").read_text())
        for m in ("baseline", "cache", "small", "route", "fast") if Path(f"results/{m}.json").exists()}
base = sum(r["cost"] for r in rows["baseline"]) / len(rows["baseline"]) * 1000

print(f"{'mode':9} {'$ per 1k':>9} {'vs base':>8} {'cache hit':>9} {'ttft p50':>8} {'e2e p50':>8} {'e2e p95':>8} {'gate':>6}")
for mode, rs in rows.items():
    per_k = sum(r["cost"] for r in rs) / len(rs) * 1000
    hit = sum(r["cached"] for r in rs) / sum(r["input"] for r in rs)
    e2e = sorted(r["e2e"] for r in rs)
    print(f"{mode:9} {per_k:9.2f} {(per_k / base - 1):+8.0%} {hit:9.0%} "
          f"{statistics.median(r['ttft'] for r in rs):7.2f}s {statistics.median(e2e):7.2f}s "
          f"{e2e[max(0, round(.95 * len(e2e)) - 1)]:7.2f}s {sum(r['pass'] for r in rs):>3}/{len(rs)}")

for job in ("batch", "background"):
    p = Path(f"results/{job}.json")
    if p.exists():
        j = json.loads(p.read_text())
        print(f"{job:10} {j['status']} after {j['minutes']:.0f} min, ${j['cost']:.5f}")
print("== DONE == report")
