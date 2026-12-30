# Standard tier, $ per 1M tokens, from the pricing page (read 2026-11-24). Check the current page before you rely on it.
PRICES = {
    #               input  cached  30m write  output
    "gpt-6.2-sol": (2.00, 0.10, 2.50, 10.00),
    "gpt-6-luna":  (0.10, 0.01, 0.125, 0.50),
}
TIER = {"default": 1.0, "fast": 2.0, "priority": 2.0, "batch": 0.5, "8h": 0.6, "2h": 0.7}
SMALL, BIG = "gpt-6-luna", "gpt-6.2-sol"


def cost(model, inp, cached, written, out, tier="default"):
    p_in, p_cached, p_write, p_out = PRICES[model]
    fresh = inp - cached - written
    dollars = fresh * p_in + cached * p_cached + written * p_write + out * p_out
    return dollars / 1_000_000 * TIER.get(tier, 1.0)
