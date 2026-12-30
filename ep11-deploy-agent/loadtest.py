"""Open N chat streams at the same time; report time to first word and total time."""
import asyncio
import statistics
import sys
import time

import httpx2

URL = "http://localhost:8080/chat"


async def one(client):
    start, first = time.monotonic(), None
    async with client.stream("POST", URL, json={"message": "Status of CLM-1042?"}) as response:
        async for line in response.aiter_lines():
            if line.startswith("event: delta") and first is None:
                first = time.monotonic() - start
    return first, time.monotonic() - start


async def main(n):
    async with httpx2.AsyncClient(timeout=120) as client:
        results = await asyncio.gather(*(one(client) for _ in range(n)))
    firsts = sorted(f for f, _ in results)
    print(f"{n} streams | first word: median {statistics.median(firsts):.1f}s, slowest {firsts[-1]:.1f}s"
          f" | all done in {max(t for _, t in results):.1f}s")
    print("== DONE ==")


asyncio.run(main(int(sys.argv[1])))
