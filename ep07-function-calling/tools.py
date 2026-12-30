"""The tools the model may ask for. Strict mode: every property required, nothing extra."""

LOOKUP_CLAIM = {
    "type": "function",
    "name": "lookup_claim",
    "description": "Look up an insurance claim by its ID (format CLM-1234). Returns type, amount and status.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "claim_id": {"type": "string", "description": "Claim ID, for example CLM-1001"},
        },
        "required": ["claim_id"],
        "additionalProperties": False,
    },
}

CREATE_CLAIM = {
    "type": "function",
    "name": "create_claim",
    "description": "File a new claim on the signed-in customer's policy. Only when the customer clearly asks to file one.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "claim_type": {"type": "string", "enum": ["auto_glass", "auto_collision", "water_damage", "theft"]},
            "amount_usd": {"type": "number", "description": "Amount claimed, in US dollars"},
            "description": {"type": "string", "description": "One sentence: what happened"},
            "incident_date": {"type": ["string", "null"], "description": "YYYY-MM-DD if the customer gave it, else null"},
        },
        "required": ["claim_type", "amount_usd", "description", "incident_date"],
        "additionalProperties": False,
    },
}

TOOLS = [LOOKUP_CLAIM, CREATE_CLAIM]
