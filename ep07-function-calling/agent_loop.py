"""TechTrapture Claims Desk: the function-calling loop. The model proposes, our code executes."""
import json
import os
import sys
import uuid

import httpx
from openai import OpenAI

from tools import TOOLS

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
API = "http://127.0.0.1:8077"
SESSION = {"session_id": "sess-7f3a", "policy_id": "POL-2207"}  # from the login, never from the model
PRICE = {"gpt-6-luna": (0.10, 0.50), "gpt-6.2-sol": (2.00, 10.00)}  # $ per 1M tokens: input, output
FLAGS = {a for a in sys.argv[1:] if a.startswith("--")}
INSTRUCTIONS = "You are the TechTrapture Claims Desk assistant. Use the tools for any claim data, never guess. Be brief, no follow-up questions."

client = OpenAI()


def lookup_claim(args, call_id):
    r = httpx.get(f"{API}/claims/{args['claim_id']}")
    return json.dumps(r.json()) if r.status_code == 200 else '{"error": "CLAIM_NOT_FOUND"}'


def create_claim(args, call_id):
    body = {**args, "policy_id": SESSION["policy_id"]}
    for attempt in (1, 2):
        if "--naive" in FLAGS:
            key = str(uuid.uuid4())  # a new key per attempt = no protection at all
        else:
            key = f"{SESSION['session_id']}:{call_id}"  # same call -> same key on every retry
        r = httpx.post(f"{API}/claims", json=body, headers={"Idempotency-Key": key})
        if "--lose-reply" in FLAGS and attempt == 1:
            print("     !! reply lost on the network (simulated), retrying")
            continue
        return json.dumps(r.json())


DISPATCH = {"lookup_claim": lookup_claim, "create_claim": create_claim}


def run(user_msg):
    read_only = "--read-only" in FLAGS
    tool_choice = "auto"
    if read_only:  # same tool list (cache-friendly), but this session may only read
        tool_choice = {"type": "allowed_tools", "mode": "auto", "tools": [{"type": "function", "name": "lookup_claim"}]}
    items = [{"role": "user", "content": user_msg}]
    tokens_in = tokens_out = 0

    for step in range(1, 6):  # loop cap: a runaway loop can't burn money
        resp = client.responses.create(
            model=MODEL, instructions=INSTRUCTIONS, input=items, tools=TOOLS,
            tool_choice=tool_choice,
            parallel_tool_calls=read_only,
        )
        tokens_in += resp.usage.input_tokens
        tokens_out += resp.usage.output_tokens
        calls = [o for o in resp.output if o.type == "function_call"]
        if not calls:
            print(f"\n[answer] {resp.output_text}")
            break
        print(f"[step {step}] model asked for {len(calls)} call(s)")
        items += resp.output  # 1. the calls go back first
        for c in calls:
            print(f"  -> {c.name}({c.arguments})  call_id={c.call_id}")
            try:
                out = DISPATCH[c.name](json.loads(c.arguments), c.call_id)
            except httpx.HTTPError as e:
                out = json.dumps({"error": type(e).__name__})
            print(f"  <- {out}")
            items.append({"type": "function_call_output", "call_id": c.call_id, "output": out})  # 2. then results, by call_id
    else:
        print("\n[stopped] loop cap reached")

    p_in, p_out = PRICE.get(MODEL, PRICE["gpt-6-luna"])
    cost = tokens_in / 1e6 * p_in + tokens_out / 1e6 * p_out
    print(f"\nusage: {tokens_in} in / {tokens_out} out = ${cost:.5f} on {MODEL} (${cost * 1000:.2f} per 1,000 requests)")
    print("== DONE ==")


if __name__ == "__main__":
    run(" ".join(a for a in sys.argv[1:] if not a.startswith("--")))
