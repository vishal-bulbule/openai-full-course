"""TechTrapture Claims Desk: write today's claims as a CSV (40 fake claims, synthetic data)."""
import csv
import random

random.seed(12)  # same 40 claims on every run
TYPES = ["auto_glass", "water_damage", "theft", "storm", "fire", "liability"]
NAMES = ["Ava Stone", "Leo Park", "Mia Grant", "Noah Reyes", "Zoe Hart", "Eli Moss", "Ivy Lane", "Max Cole"]

with open("claims_today.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["claim_id", "customer", "type", "amount_usd", "status"])
    for i in range(40):
        amount = random.choice([random.randint(300, 4_800), random.randint(5_200, 18_000)])
        status = random.choice(["approved", "approved", "pending", "rejected"])
        w.writerow([f"CLM-{2001 + i}", random.choice(NAMES), random.choice(TYPES), amount, status])
print("wrote claims_today.csv: 40 synthetic claims")
