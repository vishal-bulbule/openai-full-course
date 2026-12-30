"""Download the report the hosted agent left in /workspace/outputs (artifacts outlive the sandbox)."""
import sys

from openai import OpenAI

client = OpenAI()
session_id = sys.argv[1] if len(sys.argv) > 1 else open("last_session.txt").read().strip()

for artifact in client.beta.agents.sessions.artifacts.list(session_id):
    print(f"[artifact] {artifact.path}  {artifact.size_bytes} bytes  turn {artifact.turn_id[:18]}...")
    if artifact.path.endswith("summary.md"):
        data = client.beta.agents.sessions.artifacts.content(artifact.id, session_id=session_id)
        open("summary.md", "wb").write(data.content)
        print("saved summary.md")
print("== DONE ==")
