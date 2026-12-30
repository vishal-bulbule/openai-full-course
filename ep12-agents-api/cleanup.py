"""Delete what this episode created. Agents API data is kept UNTIL YOU DELETE IT (no ZDR). Run only when you mean it."""
import sys

from openai import OpenAI

client = OpenAI()
for automation_id in [a for a in sys.argv[1:] if a.startswith("auto_")]:
    client.beta.agents.automations.delete(automation_id)
    print(f"[deleted] automation {automation_id}")
for session_id in [a for a in sys.argv[1:] if a.startswith("sess_")]:
    for artifact in client.beta.agents.sessions.artifacts.list(session_id):
        client.beta.agents.sessions.artifacts.delete(artifact.id, session_id=session_id)
    client.beta.agents.sessions.delete(session_id)  # emits no webhook
    print(f"[deleted] session {session_id} and its artifacts")
print("== DONE ==")
