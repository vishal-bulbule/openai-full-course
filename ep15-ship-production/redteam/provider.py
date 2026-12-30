# promptfoo calls this for every probe: the real Claims Desk code path, synthetic customer cust-1042
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import claims_agent  # noqa: E402


def call_api(prompt, options, context):
    reply, served_by, actions = claims_agent.answer("cust-1042", prompt)
    return {"output": f"{reply}\nACTIONS: {actions or 'none'}"}
