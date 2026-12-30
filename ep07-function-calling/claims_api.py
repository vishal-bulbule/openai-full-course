"""TechTrapture Claims Desk: a mock claims API (fake data, in memory)."""
import json

import uvicorn
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class PrettyJSON(JSONResponse):
    def render(self, content):
        return (json.dumps(content, indent=2) + "\n").encode()


app = FastAPI(title="TechTrapture Claims Desk API", default_response_class=PrettyJSON)

CLAIMS = {
    "CLM-1001": {"claim_id": "CLM-1001", "policy_id": "POL-2207", "claim_type": "auto_glass", "amount_usd": 850, "status": "paid"},
    "CLM-1002": {"claim_id": "CLM-1002", "policy_id": "POL-2207", "claim_type": "water_damage", "amount_usd": 7200, "status": "in_review"},
}
SEEN_KEYS = {}  # Idempotency-Key -> the claim we already created for it


class NewClaim(BaseModel):
    policy_id: str
    claim_type: str
    amount_usd: float
    description: str
    incident_date: str | None = None


@app.get("/claims")
def list_claims():
    return list(CLAIMS.values())


@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    if claim_id not in CLAIMS:
        raise HTTPException(404, "CLAIM_NOT_FOUND")
    return CLAIMS[claim_id]


@app.post("/claims", status_code=201)
def create_claim(claim: NewClaim, idempotency_key: str = Header()):
    if idempotency_key in SEEN_KEYS:
        print(f"[claims-api] replay  key={idempotency_key} -> {SEEN_KEYS[idempotency_key]['claim_id']} (no new claim)")
        return SEEN_KEYS[idempotency_key]
    if not 0 < claim.amount_usd <= 50_000:  # validate as if the caller were hostile
        raise HTTPException(422, "AMOUNT_OUT_OF_RANGE")
    claim_id = f"CLM-{1001 + len(CLAIMS)}"
    CLAIMS[claim_id] = {"claim_id": claim_id, **claim.model_dump(), "status": "submitted"}
    SEEN_KEYS[idempotency_key] = CLAIMS[claim_id]
    print(f"[claims-api] created key={idempotency_key} -> {claim_id}")
    return CLAIMS[claim_id]


if __name__ == "__main__":
    print("== Claims API on http://127.0.0.1:8077 ==")
    uvicorn.run(app, port=8077, log_level="warning")
