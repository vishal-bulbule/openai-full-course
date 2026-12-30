"""The same nightly job, self-hosted: Agents SDK in YOUR process, your tools, your cron, your pager.

Cron line on your own server (cron uses the server's time zone unless you set CRON_TZ):
CRON_TZ=America/New_York
0 7 * * 1-5  cd /srv/claims-desk && .venv/bin/python self_hosted_equivalent.py >> nightly.log 2>&1
"""
import csv
import json
import os
from collections import Counter

from agents import Agent, Runner, function_tool

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")


@function_tool
def claims_stats() -> str:
    """Counts by status, total amount, and approved claims over $5,000, computed from claims_today.csv."""
    rows = list(csv.DictReader(open("claims_today.csv")))
    big = [r for r in rows if r["status"] == "approved" and int(r["amount_usd"]) > 5_000]
    return json.dumps({"by_status": Counter(r["status"] for r in rows), "total_usd": sum(int(r["amount_usd"]) for r in rows),
                       "needs_human": big})


@function_tool
def write_summary(markdown: str) -> str:
    """Save the summary report as summary_selfhosted.md."""
    open("summary_selfhosted.md", "w").write(markdown)
    return "saved"


clerk = Agent(
    name="Night clerk",
    model=MODEL,
    instructions="Call claims_stats, then write_summary with a short markdown report (status counts, total, the "
    "approved claims over $5,000 as a table). Reply with one line: how many claims need a human.",
    tools=[claims_stats, write_summary],
)

result = Runner.run_sync(clerk, "Run tonight's claims summary.")
u = result.context_wrapper.usage
print(f"[answer] {result.final_output}")
print(f"tokens: {u.input_tokens:,} in / {u.output_tokens:,} out = ${(u.input_tokens * 0.10 + u.output_tokens * 0.50) / 1e6:.4f}, no sandbox fee")
print("== DONE ==")
