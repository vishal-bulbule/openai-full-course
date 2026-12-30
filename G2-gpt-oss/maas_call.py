"""One Claims Desk FAQ question to gpt-oss on Google Cloud (managed, pay per token, no endpoint to deploy)."""
import os
import time

from openai import OpenAI

from gcp_token import token

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
BASE_URL = f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/endpoints/openapi"
MODEL = "openai/gpt-oss-120b-maas"
PRICE_IN, PRICE_OUT = 0.09, 0.36  # $ per 1M tokens, partner-models pricing page

client = OpenAI(base_url=BASE_URL, api_key=token())  # same SDK as OpenAI; only base_url and auth change

if __name__ == "__main__":
    start = time.time()
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are the TechTrapture Claims Desk FAQ assistant. Answer in two sentences."},
            {"role": "user", "content": "What is a deductible on a home insurance claim?"},
        ],
        max_tokens=300,
    )
    u = reply.usage
    print(f"[gpt-oss] {reply.choices[0].message.content.strip()}")
    print(f"latency {time.time() - start:.2f} s   tokens {u.prompt_tokens} in / {u.completion_tokens} out")
    print(f"cost ${(u.prompt_tokens * PRICE_IN + u.completion_tokens * PRICE_OUT) / 1e6:.6f}   (= ${(u.prompt_tokens * PRICE_IN + u.completion_tokens * PRICE_OUT) / 1e3:.3f} per 1,000 like it)")
    print("== DONE ==")
