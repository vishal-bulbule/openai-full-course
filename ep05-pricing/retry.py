# A 429 is not one error. Retry rate limits; never retry spend, usage or credit errors.
import random, sys, time
import httpx
from openai import OpenAI, RateLimitError, InternalServerError

NO_RETRY = {"project_spend_limit_exceeded", "organization_spend_limit_exceeded",
            "organization_usage_limit_exceeded", "credit_balance_exhausted", "insufficient_quota"}


def call(client, **kw):
    deadline = time.monotonic() + 60                 # total time budget, not just a retry count
    for attempt in range(6):
        try:
            return client.responses.create(**kw)
        except (RateLimitError, InternalServerError) as e:
            if e.code in NO_RETRY:
                print(f"  attempt {attempt + 1}: {e.code} -> do NOT retry, page a human")
                raise
            hint = e.response.headers.get("retry-after")
            wait = max(float(hint) if hint else 0, 0.2 * 2 ** attempt) + random.uniform(0, 0.2)   # demo-sized backoff
            if time.monotonic() + wait > deadline:
                raise
            print(f"  attempt {attempt + 1}: {e.code} -> retry in {wait:.1f}s")
            time.sleep(wait)
    raise RuntimeError("gave up after 6 attempts")


# Demo without spending money: a fake OpenAI that answers 429 twice, then 200.
FAKE_OK = {"id": "resp_fake", "object": "response", "created_at": 0, "model": "gpt-6-luna", "status": "completed",
           "output": [{"type": "message", "id": "msg_fake", "role": "assistant", "status": "completed",
                       "content": [{"type": "output_text", "text": "Claim triaged.", "annotations": []}]}]}


def fake_openai(code, failures=2):
    state = {"n": 0}
    def handler(request):
        state["n"] += 1
        if state["n"] <= failures:
            body = {"error": {"message": f"fake {code}", "type": "rate_limit_error", "code": code}}
            return httpx.Response(429, json=body, headers={"retry-after": "0.5"})
        return httpx.Response(200, json=FAKE_OK)
    return OpenAI(api_key="fake", max_retries=0, http_client=httpx.Client(transport=httpx.MockTransport(handler)))


for code in sys.argv[1:] or ["rate_limit_exceeded", "project_spend_limit_exceeded"]:
    print(f"{code}:")
    try:
        r = call(fake_openai(code), model="gpt-6-luna", input="hi")
        print(f"  ok after retries: {r.output_text}")
    except RateLimitError:
        print("  stopped: shown to the user as 'temporarily unavailable, your claim is saved'")
print("== DONE ==")
