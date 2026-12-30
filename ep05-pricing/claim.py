POLICY = ("Claims Desk triage rules (synthetic). Categories: water damage, theft, fire, auto, liability. "
          "Urgency is high if the home is unsafe or uninhabitable, medium if repairs are needed within a week, "
          "low otherwise. Always list missing documents: photos, invoices, police report for theft, repair estimate. ") * 6
CLAIM = "Policy P-1042. Water damage to kitchen floor on Nov 2. Plumber invoice $2,350 attached."
MESSAGES = [
    {"role": "developer", "content": POLICY + "Reply with: category, urgency (low/med/high), missing documents."},
    {"role": "user", "content": CLAIM},
]
