import random

# Synthetic Claims Desk traffic: 70% simple lookups, 30% claim reasoning.
# "expect" is a regex the answer must contain: our tiny quality gate.
SIMPLE = [
    ("What's the status of claim CLM-1003?", r"IN REVIEW"),
    ("Is claim CLM-1001 approved yet?", r"APPROVED"),
    ("Has CLM-1010 been paid?", r"PAID"),
    ("What's the deductible on Home Standard?", r"\$500"),
    ("What are your phone hours on Saturday?", r"9\s?am.{0,8}1\s?pm"),
    ("How long does an approved claim take to pay?", r"3 business days"),
    ("Can I send my documents by email?", r"(?i)\bnot\b|\bno\b|app"),
    ("What's the status of CLM-1004?", r"DOCUMENTS NEEDED"),
]
COMPLEX = [
    ("My basement flooded after heavy rain and I'm on Home Standard without any rider. "
     "The same week a pipe burst in my kitchen. What's covered and how many deductibles?", r"\$500"),
    ("I'm on Home Basic. A slow leak behind my bath went on for about three weeks and now there's mould. "
     "Will you pay for the repair?", r"(?i)not cover|n.t cover|won.t|\bno\b"),
    ("Claim CLM-1008 is for a stolen ring worth $6,200 on Home Standard. "
     "How much could actually be paid, and does it need extra approval?", r"\$5,000"),
    ("My flat was damaged by water from the flat above and I had to stay in a hotel for 4 nights. "
     "I'm on Home Basic. What can I claim?", r"(?i)hotel"),
]


def make_traffic(n, seed=42):
    rng = random.Random(seed)  # same traffic every run, so modes are comparable
    reqs = []
    for i in range(n):
        kind = "simple" if rng.random() < 0.7 else "complex"
        text, expect = rng.choice(SIMPLE if kind == "simple" else COMPLEX)
        reqs.append({"id": i + 1, "kind": kind, "text": text, "expect": expect})
    return reqs


if __name__ == "__main__":
    for r in make_traffic(20):
        print(f"#{r['id']:02} {r['kind']:7} {r['text'][:70]}")
