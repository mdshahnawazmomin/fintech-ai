import json
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi import HTTPException
from pydantic import BaseModel

from data_generator import synthetic_transactions
from genai_service import explain
from policy_rag import retrieve
from risk_engine import FraudRiskEngine
from schemas import Transaction


app = FastAPI(title="FinSight AI", version="1.0.0")
engine = FraudRiskEngine()
transactions = synthetic_transactions(40)
case_dispositions: dict[str, str] = {}


class Disposition(BaseModel):
    status: str


@app.get("/api/health")
async def health():
    return {"status": "healthy", "models": ["random_forest", "policy_rules", "bm25"], "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/transactions")
async def transaction_feed(limit: int = 40):
    return transactions[: max(1, min(limit, 100))]


@app.get("/api/cases")
async def cases():
    cases = []
    for record in transactions:
        analyzed = analyze_record(record)
        if analyzed["decision"] != "APPROVE":
            analyzed["disposition"] = case_dispositions.get(record["transaction_id"], "Unassigned")
            cases.append(analyzed)
    return cases[:25]


@app.get("/api/policies")
async def policies():
    return [
        {"id": "FRM-204", "title": "High-Value Transaction", "severity": "Critical", "text": "Transactions at or above 10,000 require additional verification and may be declined when repeated authentication failures are present.", "owners": ["Fraud", "Payments"]},
        {"id": "AUTH-310", "title": "Device and Account Change", "severity": "High", "text": "A device change combined with a new account or repeated failed attempts is a strong account-takeover indicator.", "owners": ["Identity", "Fraud"]},
        {"id": "AML-101", "title": "High-Risk Jurisdiction", "severity": "High", "text": "Cross-border activity requires enhanced due diligence when customer and merchant countries differ.", "owners": ["AML", "Compliance"]},
        {"id": "MCC-145", "title": "Sensitive Merchant Categories", "severity": "Medium", "text": "Crypto and gaming transactions carry elevated risk and should be evaluated with amount, hour, and channel evidence.", "owners": ["Fraud", "Risk"]},
        {"id": "OPS-220", "title": "Analyst Disposition", "severity": "Medium", "text": "Manual review is for ambiguous cases. Final decisions require documented evidence and escalation when confidence is low.", "owners": ["Operations"]},
    ]


@app.post("/api/cases/{transaction_id}/disposition")
async def set_disposition(transaction_id: str, disposition: Disposition):
    if disposition.status not in {"Unassigned", "Escalated", "Confirmed Fraud", "Cleared"}:
        raise HTTPException(status_code=422, detail="Invalid disposition")
    case_dispositions[transaction_id] = disposition.status
    return {"transaction_id": transaction_id, "disposition": disposition.status}


@app.post("/api/transactions/generate")
async def generate_transaction():
    record = synthetic_transactions(1)[0]
    record["transaction_id"] = f"TX-{100000 + len(transactions)}"
    record["timestamp"] = datetime.now(timezone.utc).isoformat()
    transactions.insert(0, record)
    if len(transactions) > 100:
        transactions.pop()
    return analyze_record(record)


def analyze_record(record: dict) -> dict:
    result = engine.score(record)
    return {
        "transaction_id": record["transaction_id"],
        "customer_id": record["customer_id"],
        "amount": record["amount"],
        "merchant_category": record["merchant_category"],
        "country": record["country"],
        "customer_country": record["customer_country"],
        "timestamp": record["timestamp"],
        **result,
    }


@app.post("/api/analyze")
async def analyze(transaction: Transaction):
    record = transaction.model_dump()
    risk = engine.score(record)
    query = f"{risk['decision']} {risk['triggered_rules']} {record['merchant_category']} {record['country']}"
    policies = retrieve(query)

    async def events():
        yield f"data: {json.dumps({'type': 'risk', 'data': risk})}\n\n"
        yield f"data: {json.dumps({'type': 'policies', 'data': policies})}\n\n"
        explanation = await explain(record, risk, policies)
        yield f"data: {json.dumps({'type': 'explanation', 'data': explanation})}\n\n"
        yield "data: {\"type\":\"done\",\"data\":true}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    with open("dashboard.html", "r", encoding="utf-8") as file:
        return file.read()
