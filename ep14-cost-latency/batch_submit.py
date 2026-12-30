import json
import sys
import time
from pathlib import Path

from openai import OpenAI

from prices import cost
from prompt import POLICY

client = OpenAI()
MODEL = "gpt-6-luna"
CLAIMS = ["CLM-1001", "CLM-1003", "CLM-1004", "CLM-1005", "CLM-1006", "CLM-1008", "CLM-1010", "CLM-1012"]
STATE = Path("batch.json")
GIVE_UP_S = 25 * 60  # after 25 minutes, status() reports it as still running


def submit():
    # The nightly job nobody is waiting for: one summary line per open claim, at half price.
    with open("batch_input.jsonl", "w") as f:
        for claim in CLAIMS:
            body = {"model": MODEL, "max_output_tokens": 200, "reasoning": {"effort": "low"},
                    "input": [{"role": "developer", "content": POLICY},
                              {"role": "user", "content": f"One line for the adjusters' morning report on {claim}: status and next step."}]}
            f.write(json.dumps({"custom_id": claim, "method": "POST", "url": "/v1/responses", "body": body}) + "\n")
    upload = client.files.create(file=open("batch_input.jsonl", "rb"), purpose="batch")
    batch = client.batches.create(input_file_id=upload.id, endpoint="/v1/responses", completion_window="24h")
    STATE.write_text(json.dumps({"batch_id": batch.id, "input_file_id": upload.id, "submitted": time.time()}))
    print(f"file {upload.id}\nbatch {batch.id}  status {batch.status}  window 24h  price -50%")
    print("== DONE == batch submit")


def status():
    s = json.loads(STATE.read_text())
    b = client.batches.retrieve(s["batch_id"])
    done = b.request_counts.completed if b.request_counts else 0
    print(f"== BATCH {b.status} == {done}/{len(CLAIMS)}")
    if b.status not in ("completed", "failed", "expired", "cancelled") and time.time() - s["submitted"] > GIVE_UP_S:
        print(f"== BATCH still {b.status} after {(time.time() - s['submitted']) / 60:.0f} min ==")


def fetch():
    s = json.loads(STATE.read_text())
    b = client.batches.retrieve(s["batch_id"])
    minutes = (time.time() - s["submitted"]) / 60
    print(f"batch {b.id}  status {b.status}  after {minutes:.0f} min")
    got, dollars = set(), 0.0
    if b.output_file_id:
        for line in client.files.content(b.output_file_id).text.splitlines():
            row = json.loads(line)
            body = row["response"]["body"]
            text = "".join(c["text"] for o in body["output"] if o["type"] == "message" for c in o["content"] if c["type"] == "output_text")
            u = body["usage"]
            dollars += cost(MODEL, u["input_tokens"], u["input_tokens_details"]["cached_tokens"], 0, u["output_tokens"], "batch")
            got.add(row["custom_id"])
            print(f"  {row['custom_id']}  {text.strip()[:90]}")
    missing = [c for c in CLAIMS if c not in got]
    if missing:
        # An expired batch still bills (and returns) what finished. Resubmit only what is missing.
        print(f"  not back yet: {', '.join(missing)}  -> resubmit only these custom_ids, never the whole file")
    Path("results").mkdir(exist_ok=True)
    Path("results/batch.json").write_text(json.dumps({"status": b.status, "minutes": minutes, "done": len(got), "cost": dollars}))
    print(f"{len(got)}/{len(CLAIMS)} summaries  ${dollars:.5f} at the Batch price (half of Standard)")
    print("== DONE == batch fetch")


if __name__ == "__main__":
    {"submit": submit, "status": status, "fetch": fetch}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
