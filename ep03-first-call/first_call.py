import os, sys
from openai import OpenAI, OpenAIError, APIStatusError

MODEL = sys.argv[1] if len(sys.argv) > 1 else os.getenv("OPENAI_MODEL", "gpt-6-luna")
RATES = {"gpt-6-luna": (0.10, 0.50), "gpt-6.2-sol": (2.00, 10.00)}   # $ per 1M tokens (in, out), pricing page 2026-11-24
CLAIM = "Policy P-1042. Water damage to kitchen floor on Nov 2. Plumber invoice $2,350 attached."

extra = {}
if os.getenv("TEMPERATURE"):                       # old tutorials set temperature; we try it on purpose
    extra["temperature"] = float(os.getenv("TEMPERATURE"))

try:
    client = OpenAI()
    response = client.responses.create(
        model=MODEL,
        input=[
            {"role": "developer", "content": "You are Claims Desk triage. Reply with: category, urgency (low/med/high), missing documents."},
            {"role": "user", "content": CLAIM},
        ],
        reasoning={"effort": "low"},
        **extra,
    )
except APIStatusError as e:
    print(f"[error] {e.message}")
    sys.exit(1)
except OpenAIError as e:
    print(f"[error] {e}")
    sys.exit(1)

print(response.output_text)
print()
print("output items:", [item.type for item in response.output])   # often more than one: don't use output[0]
u = response.usage
print(f"tokens: {u.input_tokens} in, {u.output_tokens} out ({u.output_tokens_details.reasoning_tokens} reasoning)")
in_rate, out_rate = RATES[MODEL]
cost = (u.input_tokens * in_rate + u.output_tokens * out_rate) / 1_000_000
print(f"cost: ${cost:.6f} on {MODEL}  (x 1,000 calls = ${cost * 1000:.2f})")
print("== DONE ==")
