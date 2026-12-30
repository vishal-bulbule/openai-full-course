import argparse
import os
from pathlib import Path

from openai import OpenAI

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
STORE_ID = Path("store.txt").read_text().strip()
DEVELOPER = ("You answer customer questions for the TechTrapture Claims Desk. "
             "Use only the policy documents from file search. If they do not answer the question, say you don't know.")
IDK = "I can't find that in your policy documents. I've passed your question to a claims adjuster."


def answer(question, version=None, threshold=None):
    tool = {"type": "file_search", "vector_store_ids": [STORE_ID], "max_num_results": 4}
    if version:
        tool["filters"] = {"type": "eq", "key": "version", "value": version}
    if threshold:
        tool["ranking_options"] = {"score_threshold": threshold}

    r = client.responses.create(
        model=MODEL,
        input=[{"role": "developer", "content": DEVELOPER}, {"role": "user", "content": question}],
        tools=[tool],
        include=["file_search_call.results"],
        reasoning={"effort": "low"},
    )

    chunks, citations, searches = [], [], 0
    for item in r.output:
        if item.type == "file_search_call":
            searches += 1
            chunks += item.results or []
        if item.type == "message":
            for part in item.content:
                citations += [a for a in part.annotations if a.type == "file_citation"]

    # The rule: no citation, no answer
    if not citations:
        return {"text": IDK, "escalate": True, "citations": [], "chunks": chunks, "r": r, "searches": searches}
    return {"text": r.output_text, "escalate": False, "citations": citations, "chunks": chunks, "r": r, "searches": searches}


def show(a):
    print(f"\nANSWER: {a['text']}")
    print(f"escalate to a human: {a['escalate']}")
    print("\nCITATIONS:")
    for c in a["citations"]:
        print(f"  [{c.index}] {c.filename}")
    print(f"\nRETRIEVED CHUNKS ({len(a['chunks'])}):")
    for ch in a["chunks"]:
        text = " ".join(ch.text.split())[:90]
        print(f"  {ch.score:.2f}  {ch.filename:20} v{int(ch.attributes['version'])}  {text}...")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("question")
    p.add_argument("--version", type=int)
    p.add_argument("--threshold", type=float)
    args = p.parse_args()
    a = answer(args.question, args.version, args.threshold)
    show(a)
    u = a["r"].usage
    cost = (u.input_tokens * 0.10 + u.output_tokens * 0.50) / 1_000_000 + a["searches"] * 0.0025  # gpt-6-luna + $2.50 per 1k searches
    print(f"\n== DONE == {u.input_tokens} input + {u.output_tokens} output tokens, {a['searches']} search call(s), ${cost:.5f}")
