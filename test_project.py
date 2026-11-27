import pytest
from fastapi.testclient import TestClient

from app import app
from policy_rag import retrieve
from risk_engine import FraudRiskEngine


client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_risk_decline_for_critical_transaction():
    engine = FraudRiskEngine()
    result = engine.score({
        "amount": 15000,
        "merchant_category": "crypto",
        "country": "RU",
        "customer_country": "US",
        "hour": 2,
        "device_change": True,
        "account_age_days": 10,
        "failed_attempts": 5,
        "channel": "mobile",
    })
    assert result["decision"] == "DECLINE"
    assert "Multiple failed authentication attempts" in result["triggered_rules"]


def test_policy_retrieval():
    policies = retrieve("high-value failed authentication crypto", limit=3)
    assert len(policies) == 3
    assert any(policy["id"].startswith(("AML", "FRM", "AUTH", "MCC")) for policy in policies)


def test_analyze_endpoint_stream():
    response = client.post("/api/analyze", json={
        "transaction_id": "TX-TEST",
        "customer_id": "CUST-TEST",
        "amount": 6500,
        "merchant_category": "gaming",
        "country": "GB",
        "customer_country": "GB",
        "hour": 14,
        "device_change": False,
        "account_age_days": 400,
        "failed_attempts": 1,
        "channel": "card",
    })
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]


def test_generate_live_transaction():
    response = client.post("/api/transactions/generate")
    assert response.status_code == 200
    assert response.json()["transaction_id"].startswith("TX-")


def test_case_disposition():
    response = client.post(
        "/api/cases/TX-100000/disposition",
        json={"status": "Escalated"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "transaction_id": "TX-100000",
        "disposition": "Escalated",
    }


def test_policy_library():
    response = client.get("/api/policies")
    assert response.status_code == 200
    policies = response.json()
    assert len(policies) == 5
    assert any(policy["id"] == "FRM-204" for policy in policies)
