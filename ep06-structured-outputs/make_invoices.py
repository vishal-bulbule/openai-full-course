# Synthetic documents for the TechTrapture Claims Desk demo. Every vendor, person and number is made up.
from pathlib import Path

from fpdf import FPDF

DOCS = {
    "INV-1001.pdf": {
        "vendor": "Quillmore Plumbing", "number": "INV-1001", "date": "2026-11-05", "bill_to": "Dana Whitfield, claim TT-HOME-1042",
        "items": [("Emergency call-out (night)", 1, 180.00), ("Replace burst PVC pipe under sink", 1, 640.00), ("Water extraction, kitchen", 3, 230.00), ("Cabinet base panel", 2, 290.00)],
        "tax_rate": 0.08, "printed_subtotal": None,
    },
    "INV-2207.pdf": {
        "vendor": "Zentrova Restoration", "number": "INV-2207", "date": "2026-11-12", "bill_to": "Dana Whitfield, claim TT-HOME-1042",
        "items": [(f"Drying day {d}: dehumidifier + air movers", 1, 95.00) for d in range(1, 29)] + [("Moisture readings report", 1, 120.00), ("Antimicrobial treatment", 1, 310.00), ("Baseboard replacement (per ft)", 42, 6.50), ("Laminate flooring (per sq ft)", 180, 4.25), ("Labour (hours)", 16, 55.00), ("Debris disposal", 1, 140.00)],
        "tax_rate": 0.08, "printed_subtotal": None,
    },
    "INV-3310.pdf": {  # printed subtotal is wrong: the line items add up to 1,840.00
        "vendor": "Hollowbrook Glass Works", "number": "INV-3310", "date": "2026-11-09", "bill_to": "Marcus Oyelaran, claim TT-AUTO-2291",
        "items": [("Windscreen, laminated", 1, 1260.00), ("Rain sensor recalibration", 1, 340.00), ("Labour (hours)", 2, 120.00)],
        "tax_rate": 0.07, "printed_subtotal": 1480.00,
    },
    "INV-4402.pdf": {  # dated in the future
        "vendor": "Marlowe Roofing", "number": "INV-4402", "date": "2027-02-14", "bill_to": "Priya Sandoval, claim TT-HOME-3307",
        "items": [("Storm damage: replace shingles (per sq)", 6, 410.00), ("Flashing repair", 1, 380.00), ("Skip hire", 1, 260.00)],
        "tax_rate": 0.06, "printed_subtotal": None,
    },
}
LETTER = [
    "TechTrapture Insurance - Policy renewal notice",
    "", "Dana Whitfield", "14 Larkspur Lane, Springfield", "", "Policy TT-HOME-1042, renewal date 2027-01-01",
    "", "Dear Dana,", "",
    "Thank you for staying with TechTrapture Insurance. Your home policy renews on 1 January 2027.",
    "Your new annual premium is $1,240.00, up from $1,180.00, because rebuild costs in your area rose 5%.",
    "Your deductible stays at $500.00 and your contents limit stays at $20,000.00.",
    "You do not need to do anything. To change your cover, reply to this letter before 15 December 2026.",
    "", "Kind regards,", "Claims Desk, TechTrapture Insurance",
]
FOOTER = "TechTrapture Claims Desk demo - synthetic document, not a real invoice or company"


def new_pdf():
    pdf = FPDF()
    pdf.set_auto_page_break(True, margin=20)
    pdf.add_page()
    return pdf


def footer(pdf):
    pdf.set_auto_page_break(False)
    for page in range(1, pdf.page + 1):
        pdf.page = page
        pdf.set_xy(10, -15)
        pdf.set_font("Helvetica", "I", 8)
        pdf.cell(0, 5, f"{FOOTER} - page {page} of {pdf.pages_count}", align="C")


def invoice(name, d):
    pdf = new_pdf()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, d["vendor"], new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for line in (f"Invoice number: {d['number']}", f"Invoice date: {d['date']}", f"Bill to: {d['bill_to']}", "Currency: USD"):
        pdf.cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    for text, w, align in (("Description", 100, "L"), ("Qty", 20, "R"), ("Unit price", 35, "R"), ("Amount", 35, "R")):
        pdf.cell(w, 7, text, border="B", align=align)
    pdf.ln()
    pdf.set_font("Helvetica", "", 10)
    for desc, qty, price in d["items"]:
        pdf.cell(100, 7, desc)
        pdf.cell(20, 7, f"{qty:g}", align="R")
        pdf.cell(35, 7, f"{price:,.2f}", align="R")
        pdf.cell(35, 7, f"{qty * price:,.2f}", align="R", new_x="LMARGIN", new_y="NEXT")
    subtotal = d["printed_subtotal"] or round(sum(q * p for _, q, p in d["items"]), 2)
    tax = round(subtotal * d["tax_rate"], 2)
    pdf.ln(3)
    for label, value in (("Subtotal", subtotal), (f"Sales tax {d['tax_rate']:.0%}", tax), ("TOTAL DUE", round(subtotal + tax, 2))):
        pdf.set_font("Helvetica", "B" if label == "TOTAL DUE" else "", 11)
        pdf.cell(155, 7, label, align="R")
        pdf.cell(35, 7, f"{value:,.2f}", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, "Payment due within 30 days. Bank details on request.", new_x="LMARGIN", new_y="NEXT")
    footer(pdf)
    pdf.output(f"invoices/{name}")


def letter():
    pdf = new_pdf()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 9, LETTER[0], new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for line in LETTER[1:]:
        pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
    footer(pdf)
    pdf.output("invoices/policy-letter.pdf")


Path("invoices").mkdir(exist_ok=True)
for name, d in DOCS.items():
    invoice(name, d)
letter()
print("Made", ", ".join(sorted(p.name for p in Path("invoices").glob("*.pdf"))))
