from openai import OpenAI
from claim import MESSAGES

# $ per 1M tokens: input, cached input (read), cache write (30 min), output. Pricing page, 2026-11-24, short context.
RATES = {
    "gpt-6.2-astra": (8.00, 0.40, 10.00, 40.00),
    "gpt-6.2-sol":   (2.00, 0.10, 2.50, 10.00),
    "gpt-6.1-terra": (1.00, 0.05, 1.25, 5.00),
    "gpt-6-luna":    (0.10, 0.01, 0.125, 0.50),
}


def cost_usd(model, usage):
    inp, cached, write, out = RATES[model]
    d = usage.input_tokens_details
    cache_read = d.cached_tokens or 0
    cache_write = getattr(d, "cache_write_tokens", 0) or 0
    uncached = usage.input_tokens - cache_read - cache_write
    return (uncached * inp + cache_read * cached + cache_write * write + usage.output_tokens * out) / 1_000_000


client = OpenAI()
r = client.responses.create(model="gpt-6-luna", input=MESSAGES, reasoning={"effort": "low"})
u = r.usage
d = u.input_tokens_details
print(f"input {u.input_tokens} (cached {d.cached_tokens}, cache write {getattr(d, 'cache_write_tokens', 0)})"
      f" · output {u.output_tokens} (reasoning {u.output_tokens_details.reasoning_tokens})")
print()
print(f"{'model':<15}{'this request':>14}{'per 1,000':>12}")
for model in RATES:
    c = cost_usd(model, u)
    print(f"{model:<15}{c:>14.6f}{c * 1000:>12.2f}")
print("== DONE ==")
