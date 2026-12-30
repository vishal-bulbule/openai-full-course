"""TechTrapture Claims Desk API: the agent behind a streaming HTTP endpoint (Server-Sent Events)."""
import asyncio
import json
import os
import time
import uuid
from contextlib import asynccontextmanager

from agents import Runner
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.sse import EventSourceResponse, ServerSentEvent
from openai.types.responses import ResponseTextDeltaEvent
from pydantic import BaseModel

from app import limits, mock_upstream
from app.agent import MODEL, claims_agent
from app.mcp_door import mcp, mcp_app

MOCK = os.getenv("MOCK_UPSTREAM") == "1"


def log(severity, message, **fields):  # one JSON line per event, on stdout: any log system can parse it
    print(json.dumps({"severity": severity, "message": message, **fields}), flush=True)


@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        log("INFO", "ready", model="mock" if MOCK else MODEL, max_upstream=limits.MAX_UPSTREAM)
        yield
    log("INFO", "shutdown complete")


app = FastAPI(lifespan=lifespan)
app.mount("/mcp", mcp_app)


class Chat(BaseModel):
    message: str


@app.get("/healthz")
def healthz():  # liveness: no OpenAI call, so it costs nothing and never fails when OpenAI is slow
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    if MOCK or os.getenv("OPENAI_API_KEY"):
        return {"status": "ready"}
    return JSONResponse({"status": "OPENAI_API_KEY missing"}, status_code=503)


async def answer(message, request, attempt, usage):
    if MOCK:
        async for text in mock_upstream.stream(request.headers.get("x-mock-fault"), attempt):
            yield text
        return
    result = Runner.run_streamed(claims_agent, message)
    try:
        async for event in result.stream_events():
            if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
                yield event.data.delta
    finally:
        result.cancel()  # client gone or error: stop the agent run too, don't keep paying for it
    usage.update(input=result.context_wrapper.usage.input_tokens, output=result.context_wrapper.usage.output_tokens)


@app.post("/chat", response_class=EventSourceResponse)
async def chat(body: Chat, request: Request):
    rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:8]
    start, usage = time.monotonic(), {}
    log("INFO", "chat start", request_id=rid)
    async with limits.upstream:
        log("INFO", "upstream slot", request_id=rid, waited_s=round(time.monotonic() - start, 2))
        for attempt in range(1, limits.MAX_ATTEMPTS + 1):
            sent = 0
            try:
                async for text in answer(body.message, request, attempt, usage):
                    sent += 1
                    yield ServerSentEvent(event="delta", data=text)
                break
            except asyncio.CancelledError:  # FastAPI cancels us when the client disconnects
                log("WARNING", "client disconnected", request_id=rid, sent=sent)
                raise
            except Exception as e:
                code = getattr(e, "code", None) or type(e).__name__
                if limits.should_retry(e) and sent == 0 and attempt < limits.MAX_ATTEMPTS:
                    wait = limits.wait_seconds(e, attempt)
                    log("WARNING", "upstream busy, backing off", request_id=rid, code=code, attempt=attempt, wait_s=round(wait, 1))
                    await asyncio.sleep(wait)
                    continue
                log("ERROR", "upstream failed, not retrying", request_id=rid, code=code, attempt=attempt)
                yield ServerSentEvent(event="error", data={"request_id": rid, "error": code})
                return
    seconds = round(time.monotonic() - start, 2)
    log("INFO", "chat done", request_id=rid, seconds=seconds, **usage)
    yield ServerSentEvent(event="done", data={"request_id": rid, "seconds": seconds, **usage})
