"""Shared UI components, styling, and API/model helpers for Customer and Agent portals."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

import plotly.graph_objects as go
import requests
import streamlit as st

# Ensure project root is always in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

LOCAL_DEFAULT_API_URL = "http://127.0.0.1:8000"
LIVE_BACKEND_CONFIG_PATH = Path(__file__).resolve().parent / "live_backend.json"


def _read_live_backend_file() -> str:
    """Read shared backend tunnel URL from frontend/live_backend.json if present."""
    try:
        if LIVE_BACKEND_CONFIG_PATH.exists():
            data = json.loads(LIVE_BACKEND_CONFIG_PATH.read_text(encoding="utf-8"))
            url = str(data.get("api_base_url", "")).strip().rstrip("/")
            if url:
                return url
    except Exception:
        pass
    return ""


@st.cache_data(ttl=20, show_spinner=False)
def _discover_auto_api_url() -> str:
    """Prefer local FastAPI when running on the host PC; use shared live backend remotely."""
    try:
        res = requests.get(f"{LOCAL_DEFAULT_API_URL}/health", timeout=0.35)
        if res.status_code == 200:
            return LOCAL_DEFAULT_API_URL
    except Exception:
        pass

    tunnel_url = _read_live_backend_file()
    if tunnel_url:
        return tunnel_url
    return LOCAL_DEFAULT_API_URL


def get_api_base_url() -> str:
    """Resolve FastAPI backend URL (env -> st.secrets -> local -> live tunnel)."""
    env_url = os.getenv("API_BASE_URL", "").strip().rstrip("/")
    if env_url:
        return env_url

    try:
        secret_url = str(st.secrets.get("API_BASE_URL", "")).strip().rstrip("/")
        if secret_url:
            return secret_url
    except Exception:
        pass

    return _discover_auto_api_url()


API_BASE_URL = get_api_base_url()

SHARED_CSS = """
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
        max-width: 1180px;
    }

    /* Hero Banner */
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0c4a6e 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 16px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }
    .hero-card.customer-hero {
        background: linear-gradient(135deg, #0f172a 0%, #134e4a 55%, #0e7490 100%);
        border-color: rgba(45, 212, 191, 0.28);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #cbd5e1;
        margin: 0.35rem 0 0 0;
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.42rem 0.9rem;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
        border: 1px solid rgba(255, 255, 255, 0.14);
        background: rgba(15, 23, 42, 0.65);
        color: #e2e8f0;
        white-space: nowrap;
    }

    /* Elevated Cards */
    .result-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.22);
        height: 100%;
    }
    .card-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
        margin-bottom: 0.35rem;
        font-weight: 600;
    }
    .card-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #f8fafc;
        margin: 0;
    }
    .card-sub {
        font-size: 0.82rem;
        color: #94a3b8;
        margin-top: 0.25rem;
    }

    /* Ticket Feed Cards */
    .ticket-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-left: 4px solid #38bdf8;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.85rem;
    }
    .ticket-card.urgency-High { border-left-color: #ef4444; background: rgba(239, 68, 68, 0.06); }
    .ticket-card.urgency-Medium { border-left-color: #f59e0b; background: rgba(245, 158, 11, 0.05); }
    .ticket-card.urgency-Low { border-left-color: #22c55e; }
    .ticket-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.45rem;
        font-size: 0.84rem;
        color: #94a3b8;
    }
    .ticket-badges {
        display: flex;
        gap: 0.45rem;
        flex-wrap: wrap;
    }
    .pill-badge {
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .badge-red { background: rgba(239, 68, 68, 0.18); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); }
    .badge-amber { background: rgba(245, 158, 11, 0.18); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.35); }
    .badge-green { background: rgba(34, 197, 94, 0.18); color: #86efac; border: 1px solid rgba(34, 197, 94, 0.35); }
    .badge-blue { background: rgba(56, 189, 248, 0.16); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.3); }
    .badge-purple { background: rgba(168, 85, 247, 0.18); color: #d8b4fe; border: 1px solid rgba(168, 85, 247, 0.35); }

    .call-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.38rem 0.85rem;
        border-radius: 8px;
        background: linear-gradient(135deg, #16a34a, #15803d);
        color: #ffffff !important;
        text-decoration: none !important;
        font-size: 0.84rem;
        font-weight: 600;
        border: 1px solid rgba(74, 222, 128, 0.4);
    }
    .call-btn:hover {
        filter: brightness(1.1);
    }

    /* Action Callouts */
    .action-banner {
        border-radius: 12px;
        padding: 0.95rem 1.25rem;
        margin: 1rem 0 1.25rem 0;
        font-size: 0.95rem;
        font-weight: 500;
        border-left: 4px solid;
    }
    .action-high { background: rgba(239, 68, 68, 0.12); border-color: #ef4444; color: #fecaca; }
    .action-medium { background: rgba(245, 158, 11, 0.12); border-color: #f59e0b; color: #fde68a; }
    .action-low { background: rgba(34, 197, 94, 0.12); border-color: #22c55e; color: #bbf7d0; }

    /* Tabs & Widgets (supports both React Aria tabs in Streamlit >=1.37 and BaseWeb tabs) */
    .stTabs [data-baseweb="tab-list"],
    .stTabs [role="tablist"] {
        gap: 0.5rem;
        background: transparent !important;
        background-color: transparent !important;
        padding: 0.25rem 0;
        border: none !important;
        box-shadow: none !important;
    }
    .stTabs [data-baseweb="tab"],
    .stTabs [data-baseweb="tab"]:hover,
    .stTabs [data-baseweb="tab"]:focus,
    .stTabs [data-baseweb="tab"]:focus-visible,
    .stTabs [data-baseweb="tab"]:active,
    .stTabs [data-testid="stTab"],
    .stTabs [data-testid="stTab"]:hover,
    .stTabs [data-testid="stTab"]:focus,
    .stTabs [data-testid="stTab"]:focus-visible,
    .stTabs [data-testid="stTab"]:active,
    .stTabs [role="tab"],
    .stTabs [role="tab"]:hover,
    .stTabs [role="tab"]:focus,
    .stTabs [role="tab"]:focus-visible,
    .stTabs [role="tab"]:active,
    .stTabs [role="tab"][data-hovered="true"],
    .stTabs [role="tab"][data-focused="true"],
    .stTabs [role="tab"][data-focus-visible="true"],
    .stTabs [role="tab"][data-pressed="true"] {
        background: transparent !important;
        background-color: transparent !important;
        color: #f8fafc !important;
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
        padding: 0.55rem 1.05rem;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"],
    .stTabs [aria-selected="true"]:hover,
    .stTabs [aria-selected="true"]:focus,
    .stTabs [aria-selected="true"]:focus-visible,
    .stTabs [aria-selected="true"][data-focused="true"],
    .stTabs [aria-selected="true"][data-focus-visible="true"],
    .stTabs [data-selected="true"],
    .stTabs [data-selected="true"]:hover,
    .stTabs [data-selected="true"]:focus,
    .stTabs [data-selected="true"]:focus-visible {
        background: transparent !important;
        background-color: transparent !important;
        color: #38bdf8 !important;
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs .react-aria-SelectionIndicator {
        background-color: #38bdf8 !important;
    }
    .stTextArea textarea, .stTextInput input {
        border-radius: 12px !important;
        border: 1px solid #334155 !important;
        background-color: #0f172a !important;
    }
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
</style>
"""


def inject_shared_css() -> None:
    """Inject consistent dark modern styling into the current Streamlit page."""
    st.markdown(SHARED_CSS, unsafe_allow_html=True)


@st.cache_data(ttl=10, show_spinner=False)
def check_api_health() -> bool:
    """Check whether the FastAPI backend server is responsive."""
    base_url = get_api_base_url()
    try:
        res = requests.get(f"{base_url}/health", timeout=2.0)
        return res.status_code == 200
    except Exception:
        return False


def call_api_predict(text: str, phone_number: str = "") -> dict[str, Any]:
    """Call backend /predict endpoint or fall back to internal model directly."""
    clean_phone = (phone_number or "").strip()
    base_url = get_api_base_url()
    try:
        res = requests.post(
            f"{base_url}/predict",
            json={"text": text, "phone_number": clean_phone},
            timeout=15.0,
        )
        if res.status_code == 200:
            return res.json()
        if res.status_code == 400:
            st.error(res.json().get("detail", "Invalid input."))
            return {}
    except Exception:
        pass

    from backend.database import init_db, insert_complaint
    from nlp.predict import predict_sentiment

    init_db()
    pred = predict_sentiment(text)
    pred["phone_number"] = clean_phone
    try:
        pred["id"] = insert_complaint(pred)
    except Exception:
        pred["id"] = None
    pred["created_at"] = "Just now"
    return pred


def call_api_lookup_reference(reference_id: str) -> dict[str, Any] | None:
    """Look up customer ticket status by simple Ticket Number (e.g. TKT-001)."""
    clean_ref = (reference_id or "").strip()
    if not clean_ref:
        return None
    try:
        res = requests.get(f"{get_api_base_url()}/complaints/{clean_ref}", timeout=6.0)
        if res.status_code == 200:
            return res.json()
        if res.status_code == 404:
            return None
    except Exception:
        pass

    from backend.database import get_complaint_by_reference, init_db

    init_db()
    rec = get_complaint_by_reference(clean_ref)
    if rec is None:
        return None
    return {
        "id": int(rec["id"]),
        "reference_id": str(rec.get("reference_id") or f"TKT-{int(rec['id']):03d}"),
        "status": str(rec.get("status") or "Received"),
        "created_at": str(rec.get("created_at") or ""),
        "has_phone_number": bool((rec.get("phone_number") or "").strip()),
    }


def call_api_update_status(reference_id: str, new_status: str) -> bool:
    """Update a complaint's workflow status via API or direct DB fallback."""
    try:
        res = requests.patch(
            f"{get_api_base_url()}/complaints/{reference_id}/status",
            json={"status": new_status},
            timeout=6.0,
        )
        if res.status_code == 200:
            return True
    except Exception:
        pass

    from backend.database import init_db, update_complaint_status

    init_db()
    return update_complaint_status(reference_id, new_status)


def call_api_batch_predict(texts: list[str]) -> list[dict[str, Any]]:
    """Call backend /predict/batch endpoint or execute batch directly."""
    try:
        res = requests.post(
            f"{get_api_base_url()}/predict/batch",
            json={"texts": texts},
            timeout=30.0,
        )
        if res.status_code == 200:
            return res.json().get("results", [])
    except Exception:
        pass

    from backend.database import init_db, insert_complaints_batch
    from nlp.predict import predict_sentiment

    init_db()
    results = [predict_sentiment(t) for t in texts]
    try:
        ids = insert_complaints_batch(results)
        for idx, r in enumerate(results):
            r["id"] = ids[idx] if idx < len(ids) else None
            r["created_at"] = "Just now"
    except Exception:
        pass
    return results


def call_api_history(limit: int = 500) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Retrieve historical records and summary analytics."""
    try:
        res = requests.get(f"{get_api_base_url()}/history?limit={limit}", timeout=6.0)
        if res.status_code == 200:
            data = res.json()
            return data.get("records", []), data.get("analytics", {})
    except Exception:
        pass

    from backend.database import get_analytics_summary, get_history, init_db

    init_db()
    return get_history(limit=limit), get_analytics_summary()


def style_plotly(fig: go.Figure, height: int = 300) -> go.Figure:
    """Apply consistent transparent dark styling to Plotly charts."""
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=42, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0", size=12),
        title_font=dict(size=15, color="#f8fafc"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.14)", zeroline=False)
    return fig


def render_metric_card(label: str, value: str, sub: str = "", accent: str = "#f8fafc") -> str:
    """Return HTML markup for a clean elevated KPI/result card."""
    sub_html = f'<div class="card-sub">{sub}</div>' if sub else ""
    return (
        f'<div class="result-card">'
        f'<div class="card-label">{label}</div>'
        f'<div class="card-value" style="color: {accent};">{value}</div>'
        f"{sub_html}"
        f"</div>"
    )
