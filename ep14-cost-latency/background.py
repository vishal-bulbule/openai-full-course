import json
import sys
import time
from pathlib import Path

from openai import OpenAI

from prices import cost
from prompt import POLICY

client = OpenAI()
MODEL = "gpt-6-luna"
STATE = Path("background.json")


def submit():
    # Flex is winding down. For work that can wait a few hours: background mode with a discounted window.
    r = client.responses.create(
        model=MODEL,
        input=[{"role": "developer", "content": POLICY},
               {"role": "user", "content": "Write the adjusters' morning report: one line per claim that is IN REVIEW."}],
        background=True,
        background_options={"completion_window": "8h"},  # 8h = 40% off, 2h = 30% off
        service_tier="default",
        reasoning={"effort": "low"}, max_output_tokens=400,
    )
    STATE.write_text(json.dumps({"id": r.id, "submitted": time.time()}))
    print(f"response {r.id}  status {r.status}  window 8h  price -40%")
    print("== DONE == background submit")


def check(wait_s=60):
    s = json.loads(STATE.read_text())
    deadline = time.time() + wait_s  # bounded: we never block on a job that has hours to finish
    while True:
        r = client.responses.retrieve(s["id"])
        if r.status not in ("queued", "in_progress") or time.time() > deadline:
            break
        time.sleep(5)
    minutes = (time.time() - s["submitted"]) / 60
    print(f"response {r.id}  status {r.status}  after {minutes:.0f} min")
    if r.status == "completed":
        u = r.usage
        dollars = cost(MODEL, u.input_tokens, u.input_tokens_details.cached_tokens, 0, u.output_tokens, "8h")
        print(r.output_text.strip()[:400])
        print(f"{u.input_tokens} in + {u.output_tokens} out  ${dollars:.5f} at 40% off")
        Path("results").mkdir(exist_ok=True)
        Path("results/background.json").write_text(json.dumps({"status": r.status, "minutes": minutes, "cost": dollars}))
    else:
        print("still waiting: it has up to 8 hours. If it misses the window, rerun that job at Standard.")
    print("== DONE == background check")


if __name__ == "__main__":
    submit() if (sys.argv[1:] or ["check"])[0] == "submit" else check()
