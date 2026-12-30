"""TechTrapture Claims Desk: the nightly claims summary, run by OpenAI in a hosted sandbox (Agents API, beta)."""
import base64
import os

from openai import OpenAI

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
client = OpenAI()

TASK = (
    "Read /workspace/claims_today.csv. Write /workspace/outputs/summary.md with: the number of claims by status, "
    "the total amount, and a table of every APPROVED claim over $5,000 (these need a human before payout). "
    "Use Python to count, do not estimate. Reply with one line: how many claims need a human."
)
csv_b64 = base64.b64encode(open("claims_today.csv", "rb").read()).decode()

stream = client.beta.agents.sessions.create(
    agent={"model": MODEL, "instructions": "You are the TechTrapture Claims Desk night clerk. Fake data only."},
    environment={
        "type": "openai_hosted",
        "container_size": "small",  # 1 vCPU / 1 GB is plenty for a CSV
        "network": {"access": "disabled"},  # the sandbox runs model-written code: no way out
        "files": [{"type": "inline", "path": "/workspace/claims_today.csv", "data": csv_b64}],
    },
    spend_control={"limit": 25},  # stop this session at 25 cents
    metadata={"job": "nightly-claims-summary"},
    input=TASK,
    stream=True,
)

for event in stream:
    if event.type == "agent.session.created":
        session_id = event.session.id
        print(f"[session] {session_id}")
    elif event.type == "agent.session.environment.ready":
        print("[sandbox] ready")
    elif event.type == "agent.session.turn.item.done" and event.item.type == "command_execution":
        print(f"[sandbox ran] {event.item.command[:70]}... exit {event.item.exit_code}")
    elif event.type == "agent.session.turn.item.done" and getattr(event.item, "phase", None) == "final_answer":
        print("[answer]", " ".join(part.text for part in event.item.content))
    elif event.type in ("agent.session.turn.completed", "agent.session.turn.failed", "agent.session.failed"):
        print(f"[{event.type}]")
    elif event.type == "agent.session.idle":
        break  # idle means "waiting for input", not "succeeded"

turn = client.beta.agents.sessions.turns.list(session_id, limit=1).data[0]
u = turn.usage
fresh = u.input_tokens - u.input_tokens_details.cached_tokens
cost = (fresh * 0.10 + u.input_tokens_details.cached_tokens * 0.01 + u.output_tokens * 0.50) / 1e6  # gpt-6-luna
print(f"\nturn status: {turn.status}")
print(f"tokens: {u.input_tokens:,} in ({u.input_tokens_details.cached_tokens:,} cached) / {u.output_tokens:,} out = ${cost:.4f} + sandbox")
print(f"session id: {session_id}")
open("last_session.txt", "w").write(session_id)  # you need the id to fetch, audit or delete it later
print("== DONE ==")
