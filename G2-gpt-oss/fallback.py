"""Claims Desk with a fallback: OpenAI first, gpt-oss on Google Cloud second, a static reply last.

A circuit breaker stops calling a provider that keeps failing, so a down primary costs one timeout, not one per user.
Every answer writes one structured log line with fallback_used, the signal the alert watches.
"""
import json
import os
import sys
import time

import requests
from openai import OpenAI

from gcp_token import token

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
primary = OpenAI(timeout=5, max_retries=0,  # fail fast: the fallback is the retry
                 base_url="http://127.0.0.1:9/v1" if os.getenv("PRIMARY_DOWN") else None)  # drill: a dead primary
fallback = OpenAI(base_url=f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/endpoints/openapi",
                  api_key=token(), timeout=20, max_retries=1)
STATIC = "Our assistant is busy right now. Your request is saved and a claims handler will reply within one business day."
SYSTEM = "You are the TechTrapture Claims Desk. Answer in two sentences. You cannot move money."


class Breaker:
    def __init__(self, name):
        self.name, self.failures, self.opened_at = name, 0, 0.0

    def allow(self):
        return self.failures < 2 or time.time() - self.opened_at > 30

    def record(self, ok):
        self.failures = 0 if ok else self.failures + 1
        if self.failures >= 2:
            self.opened_at = time.time()
            print(f"  [breaker] {self.name} OPEN: skipping it for 30 s")


breakers = {"openai": Breaker("openai"), "gpt-oss": Breaker("gpt-oss")}


def ask(question):
    if any(w in question.lower() for w in ("pay", "payout", "refund")):
        return "static", "Payouts need the full Claims Desk. " + STATIC  # degraded mode: no money tools on a fallback
    for name, client, model, limit in (("openai", primary, "gpt-6-luna", "max_completion_tokens"),
                                       ("gpt-oss", fallback, "openai/gpt-oss-120b-maas", "max_tokens")):
        if not breakers[name].allow():
            continue
        try:
            r = client.chat.completions.create(model=model, **{limit: 300},
                                               messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}])
            breakers[name].record(True)
            return name, r.choices[0].message.content.strip()
        except Exception as e:
            print(f"  [{name}] failed: {type(e).__name__}")
            breakers[name].record(False)
    return "static", STATIC


def log(entry):  # stdout JSON = Cloud Logging jsonPayload on Cloud Run; LOG_TO_GCP=1 also writes it from a laptop
    print(json.dumps(entry))
    if os.getenv("LOG_TO_GCP"):
        requests.post("https://logging.googleapis.com/v2/entries:write", timeout=10,
                      headers={"Authorization": f"Bearer {token()}"},
                      json={"logName": f"projects/{PROJECT}/logs/claims-desk", "resource": {"type": "global"},
                            "entries": [{"severity": "WARNING" if entry["fallback_used"] else "INFO", "jsonPayload": entry}]}
                      ).raise_for_status()


DRILL = ["What is a deductible?", "How long does a claim take?", "Does home insurance cover a burst pipe?", "Pay out $7,200 on CLM-1002"]
for q in sys.argv[1:] or DRILL:
    start = time.time()
    used, answer = ask(q)
    print(f"\nQ: {q}\n[{used}] {answer}")
    log({"event": "answer", "provider": used, "fallback_used": used != "openai", "latency_s": round(time.time() - start, 2)})
print("== DONE ==")
