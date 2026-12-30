"""Upstream limits: how many OpenAI calls this container makes at once, timeouts, and what to do on errors."""
import asyncio
import os
import random

import httpx2
from agents import set_default_openai_client
from openai import AsyncOpenAI

MAX_UPSTREAM = int(os.getenv("MAX_UPSTREAM", "10"))
upstream = asyncio.Semaphore(MAX_UPSTREAM)  # per container: request number 11 waits here
MAX_ATTEMPTS = 3

# One retry layer only, ours, so every retry is logged. The SDK's own 2 retries are off, or they multiply.
if os.getenv("OPENAI_API_KEY"):
    set_default_openai_client(AsyncOpenAI(max_retries=0, timeout=httpx2.Timeout(60, connect=5)))

RETRY_CODES = {"slow_down", "rate_limit_exceeded", "server_is_overloaded"}


def should_retry(e):
    """Busy upstream: wait and retry. Quota, billing, auth, bad request: a human must act."""
    status = getattr(e, "status_code", 0)
    return getattr(e, "code", None) in RETRY_CODES or status in (408, 500, 502, 503, 504)


def wait_seconds(e, attempt):
    """Retry-After is the minimum wait; add jitter. No header: exponential backoff with jitter."""
    response = getattr(e, "response", None)
    retry_after = response.headers.get("retry-after") if response is not None else None
    if retry_after:
        return float(retry_after) + random.uniform(0, 0.5)
    return min(8, 0.5 * 2**attempt) + random.uniform(0, 0.5)
