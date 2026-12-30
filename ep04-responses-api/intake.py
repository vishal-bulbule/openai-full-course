import os
import sys

from openai import OpenAI

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

DEVELOPER = {"role": "developer", "content": "You are the TechTrapture Claims Desk intake assistant. Ask one short question per reply until you have the policy number, the date of loss, the cause and the amount. Then confirm the claim in one line."}

# A scripted customer with fake data, so every run is comparable
CUSTOMER = [
    "Hi, my kitchen flooded last night.",
    "My policy number is TT-HOME-1042.",
    "It was on 2 November, a pipe burst under the sink.",
    "The plumber quoted $2,350.",
]
BILLED = {"input": 0, "output": 0}


def user(text):
    return {"role": "user", "content": text}


def show(turn, reply, usage):
    BILLED["input"] += usage.input_tokens
    BILLED["output"] += usage.output_tokens
    print(f"\n[{turn}] customer: {CUSTOMER[turn - 1]}")
    print(f"[{turn}] desk: {reply}")
    print(f"[{turn}] input tokens billed: {usage.input_tokens}")


def manual():
    # 1. We keep the history and resend all of it. Nothing is stored at OpenAI.
    history = [DEVELOPER]
    for turn, text in enumerate(CUSTOMER, 1):
        history.append(user(text))
        r = client.responses.create(model=MODEL, input=history, store=False, reasoning={"effort": "low"})
        history.append({"role": "assistant", "content": r.output_text})
        show(turn, r.output_text, r.usage)


def chained():
    # 2. OpenAI keeps the history: stored responses, 30-day retention.
    previous = None
    for turn, text in enumerate(CUSTOMER, 1):
        new_input = [DEVELOPER, user(text)] if previous is None else [user(text)]
        r = client.responses.create(model=MODEL, input=new_input, previous_response_id=previous, reasoning={"effort": "low"})
        previous = r.id
        show(turn, r.output_text, r.usage)


def conversation():
    # 3. A durable conversation object. No 30-day TTL: you own deletion.
    conv = client.conversations.create(items=[DEVELOPER])
    print("conversation:", conv.id)
    for turn, text in enumerate(CUSTOMER, 1):
        r = client.responses.create(model=MODEL, input=[user(text)], conversation=conv.id, reasoning={"effort": "low"})
        show(turn, r.output_text, r.usage)


def trap():
    # Top-level instructions apply only to the request that sends them.
    first = client.responses.create(model=MODEL, input=[user(CUSTOMER[0])], instructions="Always reply in French.", reasoning={"effort": "low"})
    show(1, first.output_text, first.usage)
    second = client.responses.create(model=MODEL, input=[user(CUSTOMER[1])], previous_response_id=first.id, reasoning={"effort": "low"})
    show(2, second.output_text, second.usage)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "manual"
    {"manual": manual, "chained": chained, "conversation": conversation, "trap": trap}[mode]()
    cost = (BILLED["input"] * 0.10 + BILLED["output"] * 0.50) / 1_000_000  # gpt-6-luna $ per 1M tokens
    print(f"\n== DONE == {mode}: {BILLED['input']} input + {BILLED['output']} output tokens, ${cost:.5f}")
