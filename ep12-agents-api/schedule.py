"""Run the nightly summary on a schedule: 7 AM New York, weekdays (Agents API automation, beta)."""
import base64
import os
import time

from openai import OpenAI

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
client = OpenAI()
csv_b64 = base64.b64encode(open("claims_today.csv", "rb").read()).decode()

automation = client.beta.agents.automations.create(
    name="claims-desk-nightly-summary",
    type="periodic",
    expression="0 7 * * 1-5",
    timezone="America/New_York",
    target={
        "type": "new_session",
        "agent": {"model": MODEL, "instructions": "You are the TechTrapture Claims Desk night clerk. Fake data only."},
        "environment": {
            "type": "openai_hosted",
            "container_size": "small",
            "network": {"access": "disabled"},
            "files": [{"type": "inline", "path": "/workspace/claims_today.csv", "data": csv_b64}],
        },
        "input": [{"role": "user", "content": [{"type": "input_text", "text": (
            "Read /workspace/claims_today.csv and write /workspace/outputs/summary.md: claims by status, total amount, "
            "and every APPROVED claim over $5,000. Use Python to count. Reply with how many claims need a human.")}]}],
    },
)
print(f"[automation] {automation.id}  cron '0 7 * * 1-5' America/New_York")
client.beta.agents.automations.pause(automation.id)  # the demo only runs it by hand
print("[automation] paused: it will not fire on its own")

invocation = client.beta.agents.automations.invocations.create(automation.id)
print(f"[invoke] {invocation.id}  status: {invocation.status}")
while invocation.status == "queued":
    time.sleep(2)
    invocation = client.beta.agents.automations.invocations.retrieve(invocation.id, automation_id=automation.id)
print(f"[invoke] status: {invocation.status}  ->  session {invocation.session_id}")
if invocation.status != "completed":
    raise SystemExit(f"delivery failed: {invocation.error}")

session = client.beta.agents.sessions.retrieve(invocation.session_id)
print(f"[session] status right now: {session.status}   <- 'completed' above only means DELIVERED")

started = time.time()
while session.status != "idle":
    time.sleep(3)
    session = client.beta.agents.sessions.retrieve(invocation.session_id)
turn = client.beta.agents.sessions.turns.list(invocation.session_id, limit=1).data[0]
print(f"[session] idle after {time.time() - started:.0f} s   turn: {turn.status}   <- this is the real result")
print("== DONE ==")
