"""20 Claims Desk questions to managed gpt-oss: real latency (p50/p95), tokens and $ per 1,000 requests."""
import statistics
import time

from openai import OpenAI

from maas_call import BASE_URL, MODEL, PRICE_IN, PRICE_OUT
from gcp_token import token

client = OpenAI(base_url=BASE_URL, api_key=token())
QUESTIONS = ["What is a deductible?", "Does home insurance cover a burst pipe?", "How do I file a theft claim?",
             "What documents does a water damage claim need?", "Can I claim for a cracked windscreen?"] * 4

times, tin, tout = [], 0, 0
for q in QUESTIONS:
    start = time.time()
    r = client.chat.completions.create(model=MODEL, max_tokens=200, messages=[
        {"role": "system", "content": "You are the TechTrapture Claims Desk FAQ assistant. Answer in two sentences."},
        {"role": "user", "content": q}])
    times.append(time.time() - start)
    tin, tout = tin + r.usage.prompt_tokens, tout + r.usage.completion_tokens
    print(".", end="", flush=True)

times.sort()
cost = (tin * PRICE_IN + tout * PRICE_OUT) / 1e6
print(f"\n{len(times)} requests   p50 {statistics.median(times):.2f} s   p95 {times[int(len(times) * 0.95) - 1]:.2f} s   max {times[-1]:.2f} s")
print(f"tokens {tin} in / {tout} out   cost ${cost:.5f}   = ${cost / len(times) * 1000:.3f} per 1,000 requests")
print("== DONE ==")
