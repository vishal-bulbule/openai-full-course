# Three FICTIONAL policy documents for the TechTrapture Claims Desk demo. Every name, number and rule is made up.
from pathlib import Path

from fpdf import FPDF

POLICIES = {
    "auto-policy-v1.pdf": ("TechTrapture Auto Policy, version 1", "Effective 1 January 2025.", [
        ("Collision cover", "We pay to repair your car after a collision. The collision deductible is $1,000 per claim."),
        ("Windscreen", "Windscreen repair is covered with a $250 deductible. Replacement needs a photo of the damage."),
        ("Rental car", "A rental car is covered for up to 10 days, at most $40 per day, while your car is being repaired."),
        ("How to claim", "Report a collision within 30 days. Send the police report number and two photos."),
    ]),
    "auto-policy-v2.pdf": ("TechTrapture Auto Policy, version 2", "Effective 1 January 2026.", [
        ("Collision cover", "We pay to repair your car after a collision. The collision deductible is $500 per claim."),
        ("Windscreen", "Windscreen repair has no deductible. Replacement needs a photo of the damage."),
        ("Rental car", "A rental car is covered for up to 14 days, at most $50 per day, while your car is being repaired."),
        ("How to claim", "Report a collision within 30 days. Send the police report number and two photos."),
    ]),
    "home-policy-v1.pdf": ("TechTrapture Home Policy, version 1", "Effective 1 January 2026.", [
        ("Water damage", "Sudden water damage, such as a burst pipe, is covered. Slow leaks and flooding are not covered."),
        ("Deductible", "The home deductible is $750 per claim."),
        ("Contents", "Contents are covered up to $20,000. Single items over $2,500 must be listed on the schedule."),
        ("Temporary housing", "If your home cannot be lived in, we pay a hotel for up to 30 nights, at most $150 per night."),
    ]),
}
FOOTER = "FICTIONAL policy for the TechTrapture Claims Desk demo - synthetic document, not a real insurer"


def make(name, title, effective, sections):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 11)
    pdf.cell(0, 7, effective, new_x="LMARGIN", new_y="NEXT")
    for heading, text in sections:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(10, -15)
    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(0, 5, FOOTER, align="C")
    pdf.output(f"policies/{name}")


Path("policies").mkdir(exist_ok=True)
for name, (title, effective, sections) in POLICIES.items():
    make(name, title, effective, sections)
print("Made", ", ".join(sorted(p.name for p in Path("policies").glob("*.pdf"))))
