from openai import OpenAI
from claim import MESSAGES

client = OpenAI()
raw = client.responses.with_raw_response.create(model="gpt-6-luna", input=MESSAGES, reasoning={"effort": "low"})
for name, value in sorted(raw.headers.items()):
    if name.startswith("x-ratelimit"):
        print(f"{name:<34} {value}")
print("== DONE ==")
