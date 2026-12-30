"""Webhook receiver for Agents API events: verify -> queue -> 200 fast. A worker checks the REAL outcome."""
import queue
import threading

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from openai import InvalidWebhookSignatureError, OpenAI

client = OpenAI()
app = FastAPI()
jobs = queue.Queue()


@app.post("/webhook")
async def receive(request: Request):
    body = await request.body()
    try:
        event = client.webhooks.unwrap(body, request.headers)  # wrong signature or too old -> error
    except InvalidWebhookSignatureError:
        print("[webhook] REJECTED: bad signature")
        raise HTTPException(status_code=400, detail="bad signature")
    print(f"[webhook] verified {event.type} for {event.data.id[:20]}...")
    jobs.put(event)  # do the slow work later: OpenAI retries if we answer slowly
    return {"ok": True}


def worker():
    while True:
        event = jobs.get()
        if event.type != "agent.session.idle":
            continue
        session_id = event.data.id
        turn = client.beta.agents.sessions.turns.list(session_id, limit=1).data[0]  # idle is not success
        reports = [a.path for a in client.beta.agents.sessions.artifacts.list(session_id)]
        if turn.status == "completed" and any(p.endswith("summary.md") for p in reports):
            print(f"[worker] turn {turn.status}, report found: {reports[0]} -> OK, nobody gets paged")
        else:
            print(f"[worker] turn {turn.status}, reports {reports} -> PAGE the on-call, send yesterday's summary marked STALE")


threading.Thread(target=worker, daemon=True).start()

if __name__ == "__main__":
    print("== WEBHOOK READY on :8012 ==")
    uvicorn.run(app, port=8012, log_level="warning")
