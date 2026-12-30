import base64
import os
import sys
from pathlib import Path

from openai import OpenAI

from schema import Invoice, InvoiceData, business_rules

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
DEVELOPER = "You extract invoices for the TechTrapture Claims Desk. Copy every value exactly as printed, even if the maths looks wrong. Never invent values."
BILLED = {"input": 0, "output": 0}


def extract(path, schema=Invoice, detail="low", max_tokens=4000):
    pdf = base64.b64encode(path.read_bytes()).decode()
    r = client.responses.parse(
        model=MODEL,
        input=[
            {"role": "developer", "content": DEVELOPER},
            {"role": "user", "content": [
                {"type": "input_file", "filename": path.name, "file_data": f"data:application/pdf;base64,{pdf}", "detail": detail},
            ]},
        ],
        text_format=schema,
        reasoning={"effort": "low"},
        max_output_tokens=max_tokens,
        store=False,  # invoices carry personal data
    )
    BILLED["input"] += r.usage.input_tokens
    BILLED["output"] += r.usage.output_tokens
    return r


def route(r):
    # Every outcome is handled. Nothing defaults to PAY.
    if r.status == "incomplete":
        return "RETRY", f"incomplete: {r.incomplete_details.reason}"
    for item in r.output:
        for part in getattr(item, "content", None) or []:
            if part.type == "refusal":
                return "HUMAN", f"refusal: {part.refusal}"
    parsed = r.output_parsed
    if not parsed.is_invoice:
        return "HUMAN", "not an invoice"
    problems = business_rules(parsed.invoice)
    if problems:
        return "HUMAN", "; ".join(problems)
    return "PAY", f"{parsed.invoice.vendor_name}, {parsed.invoice.currency} {parsed.invoice.total:,.2f}"


def one():
    r = extract(Path("invoices/INV-1001.pdf"))
    print(r.output_parsed.model_dump_json(indent=2))


def all_files():
    for path in sorted(Path("invoices").glob("*.pdf")):
        r = extract(path)
        outcome, why = route(r)
        print(f"{path.name:18} {outcome:6} {why}")


def no_exit():
    # Same letter, schema without the is_invoice exit: every field is required, so the model must fill them
    r = extract(Path("invoices/policy-letter.pdf"), schema=InvoiceData)
    print(r.output_parsed.model_dump_json(indent=2))


def tiny():
    r = extract(Path("invoices/INV-1001.pdf"), max_tokens=16)
    print(r.status, route(r))


def detail():
    for level in ("low", "high"):
        r = extract(Path("invoices/INV-2207.pdf"), detail=level)
        print(f"detail={level:5} input tokens {r.usage.input_tokens:6}  {route(r)[0]}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    {"one": one, "all": all_files, "no-exit": no_exit, "tiny": tiny, "detail": detail}[mode]()
    cost = (BILLED["input"] * 0.10 + BILLED["output"] * 0.50) / 1_000_000  # gpt-6-luna $ per 1M tokens
    print(f"== DONE == {mode}: {BILLED['input']} input + {BILLED['output']} output tokens, ${cost:.5f}")
