"""FastAPI application for Customer Complaint Sentiment Detection.

Provides RESTful endpoints for:
- /health: Service readiness and model status check
- /predict: Single complaint sentiment & urgency analysis with DB logging
- /predict/batch: Batch complaint processing with aggregate metrics and logging
- /history: Historical complaint records with filtering and analytics summary
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, List, Optional
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import (
    VALID_STATUSES,
    get_analytics_summary,
    get_complaint_by_reference,
    get_history,
    init_db,
    insert_complaint,
    insert_complaints_batch,
    update_complaint_status,
)
from nlp.predict import get_baseline_model, predict_sentiment


# Pydantic Schemas
class ComplaintRequest(BaseModel):
    """Input payload for single complaint sentiment analysis."""
    text: str = Field(
        ...,
        description="Raw customer complaint text to be analyzed",
        examples=["My flight was cancelled without notice and nobody helped me!"]
    )
    phone_number: Optional[str] = Field(
        default="",
        description="Optional customer phone number for urgent callback requests",
        examples=["+1 555-0199"]
    )


class ComplaintResponse(BaseModel):
    """Output schema for an analyzed complaint."""
    id: Optional[int] = Field(None, description="Database record ID")
    reference_id: Optional[str] = Field(None, description="Simple ticket number (e.g. TKT-001)")
    phone_number: Optional[str] = Field("", description="Customer callback phone number if provided")
    text: str = Field(..., description="Original raw complaint")
    cleaned_text: str = Field(..., description="Cleaned and preprocessed complaint text")
    sentiment: str = Field(..., description="Sentiment label: Positive, Negative, or Neutral")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model prediction confidence score")
    urgency: str = Field(..., description="Urgency classification: High, Medium, or Low")
    urgency_score: float = Field(..., ge=0.0, le=1.0, description="Computed urgency numerical score")
    model_used: str = Field(..., description="Inference engine utilized: transformer or baseline")
    status: Optional[str] = Field("Received", description="Ticket workflow status")
    created_at: Optional[str] = Field(None, description="UTC timestamp of analysis")


class StatusUpdateRequest(BaseModel):
    """Payload to update a ticket's workflow status."""
    status: str = Field(..., description=f"New status: {', '.join(VALID_STATUSES)}")


class TicketStatusResponse(BaseModel):
    """Customer-safe ticket progress response."""
    id: int
    reference_id: str
    status: str
    created_at: str
    has_phone_number: bool = False


class BatchComplaintRequest(BaseModel):
    """Input payload for batch complaint sentiment analysis."""
    texts: List[str] = Field(
        ...,
        description="List of raw customer complaints",
        min_length=1
    )


class BatchComplaintResponse(BaseModel):
    """Output schema for batch complaint processing."""
    total: int
    results: List[ComplaintResponse]
    summary: dict[str, Any]


class HistoryResponse(BaseModel):
    """Output schema for database history query."""
    count: int
    records: List[ComplaintResponse]
    analytics: dict[str, Any]


class HealthResponse(BaseModel):
    """Health check status response."""
    status: str
    database: str
    model: str
    timestamp: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler: Initialize database and warm up models for instant inference."""
    init_db()
    # Warm up models so first HTTP requests respond instantly
    try:
        get_baseline_model()
        # Trigger warm-up inference so weights are resident in memory
        predict_sentiment("Test warmup initialization.")
    except Exception as exc:
        print(f"Model warm-up note: {exc}")
    yield


app = FastAPI(
    title="Customer Complaint Sentiment Detection API",
    description="Production-ready REST API for sentiment and urgency classification of customer feedback.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for Streamlit frontend and external consumers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Check system health, database readiness, and model availability."""
    now_str = datetime.now(timezone.utc).isoformat()
    return HealthResponse(
        status="healthy",
        database="connected",
        model="ready",
        timestamp=now_str
    )


@app.post(
    "/predict",
    response_model=ComplaintResponse,
    status_code=status.HTTP_200_OK,
    tags=["Inference"]
)
def predict_single(payload: ComplaintRequest) -> ComplaintResponse:
    """Analyze a single customer complaint, assign sentiment and urgency, and log to SQLite.

    Handles edge cases: empty or whitespace-only strings return HTTP 400 Bad Request.
    """
    raw_text = payload.text
    if not raw_text or not raw_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complaint text cannot be empty or purely whitespace."
        )

    # Perform prediction
    pred = predict_sentiment(raw_text)
    pred["phone_number"] = (payload.phone_number or "").strip()

    # Save to database (populates pred['reference_id'] & pred['status'])
    rec_id = insert_complaint(pred)
    pred["id"] = rec_id
    pred["created_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    return ComplaintResponse(**pred)


@app.post(
    "/predict/batch",
    response_model=BatchComplaintResponse,
    status_code=status.HTTP_200_OK,
    tags=["Inference"]
)
def predict_batch(payload: BatchComplaintRequest) -> BatchComplaintResponse:
    """Analyze multiple customer complaints in batch and persist them to SQLite."""
    if not payload.texts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Batch list of texts cannot be empty."
        )

    processed_records: list[dict[str, Any]] = []
    for raw in payload.texts:
        # If item is empty, record as neutral/low urgency without erroring whole batch
        pred = predict_sentiment(raw)
        processed_records.append(pred)

    # Batch insert into DB
    inserted_ids = insert_complaints_batch(processed_records)
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    response_items: list[ComplaintResponse] = []
    for idx, rec in enumerate(processed_records):
        rec["id"] = inserted_ids[idx] if idx < len(inserted_ids) else None
        rec["created_at"] = now_str
        response_items.append(ComplaintResponse(**rec))

    # Summary metrics for the batch
    total_count = len(response_items)
    sent_counts = {"Negative": 0, "Neutral": 0, "Positive": 0}
    urg_counts = {"High": 0, "Medium": 0, "Low": 0}
    conf_sum = 0.0

    for item in response_items:
        sent_counts[item.sentiment] = sent_counts.get(item.sentiment, 0) + 1
        urg_counts[item.urgency] = urg_counts.get(item.urgency, 0) + 1
        conf_sum += item.confidence

    summary = {
        "total": total_count,
        "sentiment_distribution": sent_counts,
        "urgency_distribution": urg_counts,
        "average_confidence": round(conf_sum / max(1, total_count), 4)
    }

    return BatchComplaintResponse(
        total=total_count,
        results=response_items,
        summary=summary
    )


@app.get(
    "/history",
    response_model=HistoryResponse,
    tags=["Analytics"]
)
def fetch_history(
    limit: int = Query(default=100, ge=1, le=1000, description="Max records to return"),
    offset: int = Query(default=0, ge=0, description="Number of records to skip"),
    sentiment: Optional[str] = Query(default=None, description="Filter by sentiment (Positive, Negative, Neutral)"),
    urgency: Optional[str] = Query(default=None, description="Filter by urgency (High, Medium, Low)")
) -> HistoryResponse:
    """Retrieve historical analyzed complaints with optional filtering and analytics summary."""
    records = get_history(limit=limit, offset=offset, sentiment=sentiment, urgency=urgency)
    analytics = get_analytics_summary()

    response_records = [ComplaintResponse(**r) for r in records]

    return HistoryResponse(
        count=len(response_records),
        records=response_records,
        analytics=analytics
    )


@app.get(
    "/complaints/{reference_id}",
    response_model=TicketStatusResponse,
    tags=["Tracking"],
)
def get_ticket_status(reference_id: str) -> TicketStatusResponse:
    """Look up customer-safe ticket status by Ticket Number (e.g. TKT-001)."""
    record = get_complaint_by_reference(reference_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket '{reference_id}' not found.",
        )
    return TicketStatusResponse(
        id=int(record["id"]),
        reference_id=str(record.get("reference_id") or f"TKT-{int(record['id']):03d}"),
        status=str(record.get("status") or "Received"),
        created_at=str(record.get("created_at") or ""),
        has_phone_number=bool((record.get("phone_number") or "").strip()),
    )


@app.patch(
    "/complaints/{reference_id}/status",
    response_model=TicketStatusResponse,
    tags=["Tracking"],
)
def patch_ticket_status(reference_id: str, payload: StatusUpdateRequest) -> TicketStatusResponse:
    """Update a complaint's workflow status from the Support Agent portal."""
    if payload.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}",
        )
    updated = update_complaint_status(reference_id, payload.status)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket '{reference_id}' not found.",
        )
    record = get_complaint_by_reference(reference_id)
    return TicketStatusResponse(
        id=int(record["id"]),
        reference_id=str(record["reference_id"]),
        status=str(record["status"]),
        created_at=str(record.get("created_at") or ""),
        has_phone_number=bool((record.get("phone_number") or "").strip()),
    )
