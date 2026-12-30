import os
import random
import time

from openai import OpenAI

import telemetry
from breaker import FAILOVER, RETRY, STOP, CircuitBreaker, classify

STATIC_REPLY = "We've logged your question. An adjuster will reply within one business day."
QUEUE = []  # degraded last step: park the request for a human


class Stopped(Exception):
    pass


def tier(name, model, degraded, **client_args):
    return {"name": name, "model": model, "degraded": degraded,
            "client": OpenAI(max_retries=0, timeout=20, **client_args),
            "breaker": CircuitBreaker(name)}


TIERS = [
    # PRIMARY_BASE_URL is only set in the outage drill: a dead address, nothing is billed
    tier("primary", os.getenv("PRIMARY_MODEL", "gpt-6.2-sol"), False, base_url=os.getenv("PRIMARY_BASE_URL")),
    tier("fallback", os.getenv("FALLBACK_MODEL", "gpt-6-luna"), True),
]
if os.getenv("LOCAL_MODEL"):  # optional self-hosted tier (e.g. gpt-oss-20b on Ollama); off unless set
    TIERS.append(tier("local", os.environ["LOCAL_MODEL"], True, api_key="local",
                      base_url=os.getenv("LOCAL_BASE_URL", "http://localhost:11434/v1")))


def call(make_request, user):
    for t in TIERS:
        if not t["breaker"].allow():
            print(f"  [chain] {t['name']} breaker open: skipped")
            continue
        for attempt in (1, 2):
            start = time.monotonic()
            try:
                r = make_request(t["client"], t["model"], t["degraded"])
            except Exception as e:
                kind = classify(e)
                telemetry.log(tier=t["name"], model=t["model"], status="error", error_code=getattr(e, "code", None) or type(e).__name__,
                              action=kind, latency_ms=round((time.monotonic() - start) * 1000), fallback_used=t["name"] != "primary", user=user)
                if kind == STOP:
                    raise Stopped(f"{type(e).__name__}: no failover, a human must look")
                if kind == RETRY and attempt == 1:
                    time.sleep(1 + random.random())  # bounded backoff with jitter, then fail over
                    continue
                t["breaker"].failure()
                break
            t["breaker"].success()
            telemetry.log(tier=t["name"], status="ok", error_code=None, latency_ms=round((time.monotonic() - start) * 1000),
                          fallback_used=t["name"] != "primary", user=user, **telemetry.usage_fields(r))
            return r, t
    QUEUE.append(user)
    telemetry.log(tier="static", status="static", error_code=None, latency_ms=0, fallback_used=True, user=user)
    return None, None
