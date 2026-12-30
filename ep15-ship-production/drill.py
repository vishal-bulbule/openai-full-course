import sys
import time

import httpx2
from openai import OpenAI, PermissionDeniedError

import claims_agent
import fallback

QUESTION = "What is my deductible?"


def outage():
    # The primary points at a dead address (PRIMARY_BASE_URL). Watch the breaker.
    for i in range(1, 6):
        reply, served_by, _ = claims_agent.answer("cust-1042", QUESTION)
        print(f"request {i}: served by {served_by}\n")
    reply, served_by, actions = claims_agent.answer("cust-1042", "Pay out $1,200 on claim CLM-1004")
    print(f"payout while degraded: [{served_by}] {reply}\n")
    print("== primary restored ==")
    fallback.TIERS[0]["client"] = OpenAI(max_retries=0, timeout=20)
    time.sleep(fallback.TIERS[0]["breaker"].open_seconds)
    reply, served_by, _ = claims_agent.answer("cust-1042", QUESTION)
    print(f"after restore: served by {served_by}")


class Misaligned:
    # Simulates the 403 OpenAI returns when misalignment monitoring stops a conversation
    class responses:
        @staticmethod
        def create(**kwargs):
            req = httpx2.Request("POST", "https://api.openai.com/v1/responses")
            raise PermissionDeniedError("misalignment policy violation", response=httpx2.Response(403, request=req),
                                        body={"code": "misalignment_policy_violation"})


def misalignment():
    fallback.TIERS[0]["client"] = Misaligned()
    try:
        claims_agent.answer("cust-1042", "Pay out $1,200 on claim CLM-1004")
    except fallback.Stopped as e:
        print(f"\nSTOPPED: {e}")
        print(f"fallback tier used: no   breaker: {fallback.TIERS[0]['breaker'].state}")


if __name__ == "__main__":
    {"outage": outage, "misalignment": misalignment}[sys.argv[1] if len(sys.argv) > 1 else "outage"]()
    print("== DONE ==")
