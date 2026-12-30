"""A fake OpenAI for load and failure tests: no key, no spend. Used only when MOCK_UPSTREAM=1."""
import asyncio
import os

import httpx2
from openai import RateLimitError

SECONDS = float(os.getenv("MOCK_SECONDS", "3"))
WORDS = "Claim CLM-1042 is in review for 1,850 dollars. An adjuster will call you within two working days.".split()


def fault(kind):
    """Real OpenAI error objects, so the code under test can't tell the difference."""
    request = httpx2.Request("POST", "https://mock.invalid/v1/responses")
    if kind == "slow_down":
        response = httpx2.Response(429, headers={"retry-after": "2"}, request=request)
        return RateLimitError("Slow down", response=response, body={"code": "slow_down"})
    response = httpx2.Response(429, request=request)
    return RateLimitError("Project spend limit reached", response=response, body={"code": "project_spend_limit_exceeded"})


async def stream(kind, attempt):
    if kind == "spend_limit" or (kind == "slow_down" and attempt < 3):
        raise fault(kind)
    for word in WORDS:
        await asyncio.sleep(SECONDS / len(WORDS))
        yield word + " "
