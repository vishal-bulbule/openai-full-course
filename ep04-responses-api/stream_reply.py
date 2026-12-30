import os
import sys
import time

from openai import OpenAI

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

CLAIM = "Claim TT-HOME-1042 (fake data): a pipe burst under the kitchen sink on 2 November and damaged the cabinets and the floor. Plumber quote $2,350, deductible $500, water damage from sudden leaks is covered. Write a short reply to the customer: what is covered, what they get back, and the next step."
effort = sys.argv[1] if len(sys.argv) > 1 else "low"

start, first_text, usage = time.perf_counter(), None, None
stream = client.responses.create(model=MODEL, input=CLAIM, reasoning={"effort": effort}, max_output_tokens=4000, store=False, stream=True)

for event in stream:
    if event.type == "response.output_text.delta":
        first_text = first_text or time.perf_counter()
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":  # text deltas are not "done": wait for this
        usage = event.response.usage
    elif event.type == "response.incomplete":
        sys.exit(f"\nINCOMPLETE: {event.response.incomplete_details.reason}")
    elif event.type == "error":  # mid-stream: the customer already saw part of it, so never auto-replay
        sys.exit(f"\nSTREAM ERROR: {event.message}")

total = time.perf_counter() - start
ttft = (first_text - start) if first_text else total
cost = (usage.input_tokens * 0.10 + usage.output_tokens * 0.50) / 1_000_000
print(f"\n\n== DONE == effort {effort}: first text {ttft:.2f} s, total {total:.2f} s, "
      f"reasoning tokens {usage.output_tokens_details.reasoning_tokens}, output tokens {usage.output_tokens}, ${cost:.5f}")
