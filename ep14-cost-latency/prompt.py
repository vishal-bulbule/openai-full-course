from datetime import datetime, timezone
from pathlib import Path

POLICY = Path("claims_policy.md").read_text()  # ~1,800 tokens that never change


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f UTC")


def broken_prompt(question):
    # The classic mistake: something that changes on every call sits at the TOP.
    # The prefix is different every time, so nothing can be reused from the cache.
    developer = f"Current time: {now()}\n\n{POLICY}"
    return [
        {"role": "developer", "content": developer},
        {"role": "user", "content": question},
    ]


def cached_prompt(question):
    # Stable text first, in a developer message, with an explicit cache breakpoint at its end.
    # Everything that changes (time, the question) comes after the breakpoint.
    return [
        {"role": "developer", "content": [
            {"type": "input_text", "text": POLICY,
             "prompt_cache_breakpoint": {"mode": "explicit"}},
        ]},
        {"role": "user", "content": f"Current time: {now()}\n\n{question}"},
    ]
