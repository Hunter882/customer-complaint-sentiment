"""Comprehensive test suite for Customer Complaint Sentiment Detection System.

Covers:
- Preprocessing & text cleaning edge cases
- Model inference & urgency logic
- Database operations & analytics
- FastAPI endpoints (/health, /predict, /predict/batch, /history)
- Error handling and input validation
"""

from __future__ import annotations

import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from backend.database import (
    get_analytics_summary,
    get_history,
    init_db,
    insert_complaint,
    insert_complaints_batch,
)
from backend.main import app
from data.preprocess import clean_text
from nlp.predict import compute_urgency, predict_sentiment


# Fixture for FastAPI TestClient
@pytest.fixture(scope="module")
def client() -> TestClient:
    """Provide a FastAPI TestClient instance."""
    with TestClient(app) as c:
        yield c


# Fixture for temporary isolated test database
@pytest.fixture
def temp_db(tmp_path: Path):
    """Provide an isolated temporary SQLite database for unit tests."""
    db_file = tmp_path / "test_complaints.db"
    init_db(db_file)
    return db_file


# -------------------------------------------------------------
# 1. Preprocessing Unit Tests
# -------------------------------------------------------------
class TestPreprocess:
    def test_clean_text_normal(self):
        raw = "Hello World! This is a TEST complaint."
        cleaned = clean_text(raw)
        assert cleaned == "hello world this is a test complaint"

    def test_clean_text_urls_and_html(self):
        raw = "Check this <b>link</b>: https://example.com/order?id=123 contact us at support@test.com"
        cleaned = clean_text(raw)
        assert "http" not in cleaned
        assert "<b>" not in cleaned
        assert "link" in cleaned
        assert "support@test.com" not in cleaned

    def test_clean_text_edge_cases(self):
        assert clean_text(None) == ""
        assert clean_text("") == ""
        assert clean_text("   \n\t  ") == ""
        assert clean_text(12345) == "12345"

    def test_clean_text_very_long(self):
        long_str = "complaint " * 2000
        cleaned = clean_text(long_str, max_len=100)
        assert len(cleaned) <= 100


# -------------------------------------------------------------
# 2. Urgency and Sentiment Inference Unit Tests
# -------------------------------------------------------------
class TestModelInference:
    def test_urgency_high_keyword(self):
        urgency, score = compute_urgency(
            cleaned_text="unauthorized transaction fraud immediately",
            sentiment="Negative",
            confidence=0.9
        )
        assert urgency == "High"
        assert score >= 0.70

    def test_urgency_positive_complaint(self):
        urgency, score = compute_urgency(
            cleaned_text="thank you for resolving my ticket so quickly",
            sentiment="Positive",
            confidence=0.95
        )
        assert urgency == "Low"
        assert score < 0.35

    def test_predict_sentiment_empty_input(self):
        result = predict_sentiment("")
        assert result["sentiment"] == "Neutral"
        assert result["urgency"] == "Low"
        assert result["confidence"] == 0.0

    def test_predict_sentiment_negative_complaint(self):
        # Force baseline prediction to ensure determinism during offline testing
        result = predict_sentiment(
            "My account was debited twice and customer service hung up on me. Terrible!",
            prefer_transformer=False
        )
        assert result["sentiment"] in ["Negative", "Neutral"]
        assert 0.0 <= result["confidence"] <= 1.0
        assert result["urgency"] in ["High", "Medium", "Low"]


# -------------------------------------------------------------
# 3. Database Layer Tests
# -------------------------------------------------------------
class TestDatabase:
    def test_insert_and_get_history(self, temp_db):
        record = {
            "text": "Card was stolen and charged $200 unauthorized",
            "cleaned_text": "card was stolen and charged 200 unauthorized",
            "sentiment": "Negative",
            "confidence": 0.95,
            "urgency": "High",
            "urgency_score": 0.88,
            "model_used": "baseline"
        }
        rec_id = insert_complaint(record, db_path=temp_db)
        assert rec_id > 0

        history = get_history(limit=10, db_path=temp_db)
        assert len(history) == 1
        assert history[0]["sentiment"] == "Negative"
        assert history[0]["urgency"] == "High"

    def test_batch_insert_and_analytics(self, temp_db):
        records = [
            {"text": "Late delivery", "sentiment": "Negative", "confidence": 0.8, "urgency": "Medium", "urgency_score": 0.5},
            {"text": "Great service", "sentiment": "Positive", "confidence": 0.9, "urgency": "Low", "urgency_score": 0.1},
            {"text": "Track order #12", "sentiment": "Neutral", "confidence": 0.7, "urgency": "Low", "urgency_score": 0.2},
        ]
        ids = insert_complaints_batch(records, db_path=temp_db)
        assert len(ids) == 3

        analytics = get_analytics_summary(db_path=temp_db)
        assert analytics["total_complaints"] == 3
        assert analytics["sentiment_distribution"]["Negative"] == 1
        assert analytics["sentiment_distribution"]["Positive"] == 1
        assert analytics["sentiment_distribution"]["Neutral"] == 1


# -------------------------------------------------------------
# 4. FastAPI Endpoints Tests
# -------------------------------------------------------------
class TestAPIEndpoints:
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"
        assert data["model"] == "ready"
        assert "timestamp" in data

    def test_predict_valid_complaint(self, client):
        payload = {
            "text": "My package was stolen or lost. It's been two weeks with zero updates. Terrible service!"
        }
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "sentiment" in data
        assert data["sentiment"] in ["Positive", "Negative", "Neutral"]
        assert "confidence" in data
        assert 0.0 <= data["confidence"] <= 1.0
        assert "urgency" in data
        assert data["urgency"] in ["High", "Medium", "Low"]
        assert "id" in data
        assert data["id"] is not None

    def test_predict_empty_string_returns_400(self, client):
        payload = {"text": "   "}
        response = client.post("/predict", json=payload)
        assert response.status_code == 400
        assert "cannot be empty" in response.json()["detail"].lower()

    def test_predict_missing_payload_returns_422(self, client):
        response = client.post("/predict", json={})
        assert response.status_code == 422

    def test_predict_batch_endpoint(self, client):
        payload = {
            "texts": [
                "Unauthorized charge of $500 on my card. Help immediately!",
                "Where can I find the user manual for model X?",
                "Super friendly customer support. Thank you!"
            ]
        }
        response = client.post("/predict/batch", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["results"]) == 3
        assert "summary" in data
        assert "sentiment_distribution" in data["summary"]
        assert "urgency_distribution" in data["summary"]

    def test_history_endpoint(self, client):
        response = client.get("/history?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        assert "records" in data
        assert "analytics" in data
        assert isinstance(data["records"], list)
        assert isinstance(data["analytics"], dict)

    def test_history_filtering(self, client):
        response = client.get("/history?limit=10&sentiment=Negative")
        assert response.status_code == 200
        data = response.json()
        for record in data["records"]:
            assert record["sentiment"] == "Negative"

    def test_predict_with_phone_and_ticket_tracking(self, client):
        payload = {
            "text": "I was scammed for $300, please call me back urgently!",
            "phone_number": "+91 98765 43210",
        }
        res = client.post("/predict", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["reference_id"].startswith("TKT-")
        assert data["phone_number"] == "+91 98765 43210"
        assert data["status"] == "Received"

        # Customer status lookup
        track_res = client.get(f"/complaints/{data['reference_id']}")
        assert track_res.status_code == 200
        track_data = track_res.json()
        assert track_data["reference_id"] == data["reference_id"]
        assert track_data["status"] == "Received"
        assert track_data["has_phone_number"] is True

        # Agent workflow status update
        patch_res = client.patch(
            f"/complaints/{data['reference_id']}/status",
            json={"status": "In Review"},
        )
        assert patch_res.status_code == 200
        assert patch_res.json()["status"] == "In Review"

        # Invalid ticket lookup returns 404
        missing_res = client.get("/complaints/TKT-999999")
        assert missing_res.status_code == 404


def test_frontend_api_url_resolution(monkeypatch):
    """Ensure frontend resolves API_BASE_URL from env or shared live_backend.json cleanly."""
    from frontend import agent_portal, customer_portal, ui_shared

    monkeypatch.setenv("API_BASE_URL", "https://example-backend.trycloudflare.com/")
    assert ui_shared.get_api_base_url() == "https://example-backend.trycloudflare.com"
    monkeypatch.delenv("API_BASE_URL", raising=False)

    tunnel_url = ui_shared._read_live_backend_file()
    assert tunnel_url.startswith("https://")
    assert hasattr(agent_portal, "render_agent_portal")
    assert hasattr(customer_portal, "render_customer_portal")
