import sys
from openai import OpenAI
from claim import MESSAGES

client = OpenAI()
LONG_CONTEXT = 272_000     # above this, the WHOLE request is billed at long-context rates


def count(messages, model="gpt-6-luna"):
    return client.responses.input_tokens.count(model=model, input=messages).input_tokens


text = " ".join(m["content"] for m in MESSAGES)
print(f"guess (characters / 4): {len(text) // 4} tokens")
print(f"real count (API):       {count(MESSAGES)} tokens")

if "--paste" in sys.argv:
    pasted = "Clause 14.2: water damage is covered when sudden and accidental. " * 26_000
    big = MESSAGES + [{"role": "user", "content": pasted}]
    n = count(big)
    print(f"with the pasted document: {n:,} tokens")
    if n > LONG_CONTEXT:
        print(f"[refused] over {LONG_CONTEXT:,} tokens: long-context pricing would apply to the whole request")
        print(f"          on gpt-6.2-sol the input alone would cost about ${n * 4.00 / 1_000_000:.2f} (long-context rate $4 per 1M)")
print("== DONE ==")
