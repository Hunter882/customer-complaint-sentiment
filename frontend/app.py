"""Streamlit Dashboard for Customer Complaint Sentiment Detection System.

Clean, modern, easy-to-use interface with 3 streamlined tabs:
1. Analyze One: Instant sentiment, confidence, and urgency triage with 1-click samples.
2. Upload CSV: Simple bulk upload (or instant 1-click demo), visual summary, and CSV export.
3. History & Insights: Real-time KPIs, interactive Plotly trends, and filterable complaint logs.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

# Ensure project root is always in sys.path regardless of how Streamlit is launched
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

# -------------------------------------------------------------
# Page Setup & Styling
# -------------------------------------------------------------
st.set_page_config(
    page_title="Complaint AI · Sentiment & Urgency",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

CUSTOM_CSS = """
<style>
    /* Global layout & typography */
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

    /* Styled KPI / Result Cards */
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

    /* Action Callout Banner */
    .action-banner {
        border-radius: 12px;
        padding: 0.9rem 1.2rem;
        margin: 1rem 0 1.25rem 0;
        font-size: 0.95rem;
        font-weight: 500;
        border-left: 4px solid;
    }
    .action-high {
        background: rgba(239, 68, 68, 0.12);
        border-color: #ef4444;
        color: #fecaca;
    }
    .action-medium {
        background: rgba(245, 158, 11, 0.12);
        border-color: #f59e0b;
        color: #fde68a;
    }
    .action-low {
        background: rgba(34, 197, 94, 0.12);
        border-color: #22c55e;
        color: #bbf7d0;
    }

    /* Tabs polish */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background-color: #111827;
        padding: 0.4rem;
        border-radius: 12px;
        border: 1px solid #1f2937;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.55rem 1.15rem;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1e293b !important;
        color: #38bdf8 !important;
    }

    /* Primary Buttons & Text Areas */
    .stTextArea textarea {
        border-radius: 12px !important;
        border: 1px solid #334155 !important;
        background-color: #0f172a !important;
        font-size: 0.98rem !important;
    }
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# -------------------------------------------------------------
# API & Model Helpers
# -------------------------------------------------------------
@st.cache_data(ttl=15, show_spinner=False)
def check_api_health() -> bool:
    """Check whether the FastAPI backend server is responsive."""
    try:
        res = requests.get(f"{API_BASE_URL}/health", timeout=1.2)
        return res.status_code == 200
    except Exception:
        return False


def call_api_predict(text: str) -> dict[str, Any]:
    """Call backend /predict endpoint or fall back to internal model directly."""
    try:
        res = requests.post(
            f"{API_BASE_URL}/predict",
            json={"text": text},
            timeout=10.0
        )
        if res.status_code == 200:
            return res.json()
        elif res.status_code == 400:
            st.error(res.json().get("detail", "Invalid input."))
            return {}
    except Exception:
        pass

    from backend.database import init_db, insert_complaint
    from nlp.predict import predict_sentiment

    init_db()
    pred = predict_sentiment(text)
    try:
        pred["id"] = insert_complaint(pred)
    except Exception:
        pred["id"] = None
    pred["created_at"] = "Just now"
    return pred


def call_api_batch_predict(texts: list[str]) -> list[dict[str, Any]]:
    """Call backend /predict/batch endpoint or execute batch directly."""
    try:
        res = requests.post(
            f"{API_BASE_URL}/predict/batch",
            json={"texts": texts},
            timeout=30.0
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
        res = requests.get(f"{API_BASE_URL}/history?limit={limit}", timeout=3.0)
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
        f'{sub_html}'
        f'</div>'
    )


# -------------------------------------------------------------
# Sidebar (Clean & Optional Info)
# -------------------------------------------------------------
backend_online = check_api_health()

with st.sidebar:
    st.markdown("### 🛡️ Complaint AI")
    if backend_online:
        st.success(f"Backend API Online\n\n`{API_BASE_URL}`")
    else:
        st.info("Standalone Mode Active\n\nRunning inference & SQLite directly in-app.")

    st.divider()
    with st.expander("👥 5-Person Team Modules"):
        st.markdown(
            "- **Data:** `data/preprocess.py`\n"
            "- **ML Baseline:** `ml/train.py`\n"
            "- **NLP & Urgency:** `nlp/predict.py`\n"
            "- **Backend API:** `backend/main.py`\n"
            "- **Frontend UI:** `frontend/app.py`"
        )
    st.caption("Powered by RoBERTa Transformer + TF-IDF Fallback")

# -------------------------------------------------------------
# Hero Header
# -------------------------------------------------------------
status_badge = "🟢 API Connected" if backend_online else "⚡ Standalone Engine Ready"
st.markdown(
    f"""
    <div class="hero-card">
        <div>
            <h1 class="hero-title">🛡️ Customer Complaint AI</h1>
            <p class="hero-subtitle">Instant sentiment detection, urgency triage, and customer insights in one place.</p>
        </div>
        <div class="status-pill">{status_badge}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------------
# Main Tabs (Simple, Intuitive 3-Tab Workflow)
# -------------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "🔍 Analyze Complaint",
    "📂 Batch CSV Upload",
    "📊 History & Insights"
])

# -------------------------------------------------------------
# TAB 1: Single Complaint Analysis
# -------------------------------------------------------------
with tab1:
    st.markdown("#### Paste a complaint or pick a quick example")

    if "complaint_draft" not in st.session_state:
        st.session_state["complaint_draft"] = ""

    ex_col1, ex_col2, ex_col3, ex_col4 = st.columns(4)
    if ex_col1.button("🚨 Fraud Alert", width="stretch"):
        st.session_state["complaint_draft"] = (
            "Unauthorized transaction on my card for $450! This is fraudulent. Block my card immediately!"
        )
    if ex_col2.button("📦 Broken / Late", width="stretch"):
        st.session_state["complaint_draft"] = (
            "The item arrived broken and three days late. Customer support was unhelpful. Need a refund."
        )
    if ex_col3.button("💬 General Query", width="stretch"):
        st.session_state["complaint_draft"] = (
            "Could you please confirm the estimated delivery date for order #4592?"
        )
    if ex_col4.button("🌟 Positive Praise", width="stretch"):
        st.session_state["complaint_draft"] = (
            "Thank you so much! Your support agent resolved my issue in under 5 minutes. Amazing service!"
        )

    complaint_input = st.text_area(
        "Customer message",
        key="complaint_draft",
        height=130,
        label_visibility="collapsed",
        placeholder="Type or paste a customer complaint, review, or support ticket here..."
    )

    btn_col, _ = st.columns([1.4, 3.6])
    analyze_clicked = btn_col.button("🚀 Analyze Now", type="primary", width="stretch")

    if analyze_clicked:
        if not complaint_input or not complaint_input.strip():
            st.warning("Please enter a complaint message or click one of the quick examples above.")
        else:
            with st.spinner("Detecting sentiment and urgency..."):
                result = call_api_predict(complaint_input)

            if result:
                sentiment = result.get("sentiment", "Neutral")
                confidence = float(result.get("confidence", 0.0))
                urgency = result.get("urgency", "Low")
                urgency_score = float(result.get("urgency_score", 0.0))
                model_used = result.get("model_used", "N/A")
                cleaned = result.get("cleaned_text", "")

                # Action recommendation banner
                if urgency == "High":
                    st.markdown(
                        '<div class="action-banner action-high">🚨 <strong>High Urgency — Immediate Action Needed:</strong> Escalate to priority support or fraud/legal triage right away.</div>',
                        unsafe_allow_html=True,
                    )
                elif urgency == "Medium":
                    st.markdown(
                        '<div class="action-banner action-medium">⚠️ <strong>Medium Urgency — Follow-Up Required:</strong> Assign to support queue for timely refund or resolution.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="action-banner action-low">✅ <strong>Low Urgency — Standard Queue:</strong> No critical escalation indicators detected.</div>',
                        unsafe_allow_html=True,
                    )

                sent_colors = {"Positive": "#4ade80", "Negative": "#f87171", "Neutral": "#fbbf24"}
                urg_colors = {"High": "#f87171", "Medium": "#fbbf24", "Low": "#4ade80"}
                sent_icons = {"Positive": "🟢", "Negative": "🔴", "Neutral": "🟡"}
                urg_icons = {"High": "🚨", "Medium": "⚠️", "Low": "🟢"}

                c1, c2, c3, c4 = st.columns(4)
                c1.markdown(
                    render_metric_card(
                        "Sentiment",
                        f"{sent_icons.get(sentiment, '⚪')} {sentiment}",
                        "Detected polarity",
                        sent_colors.get(sentiment, "#f8fafc"),
                    ),
                    unsafe_allow_html=True,
                )
                c2.markdown(
                    render_metric_card(
                        "Confidence",
                        f"{confidence * 100:.1f}%",
                        "Model certainty",
                        "#38bdf8",
                    ),
                    unsafe_allow_html=True,
                )
                c3.markdown(
                    render_metric_card(
                        "Urgency Level",
                        f"{urg_icons.get(urgency, '⚪')} {urgency}",
                        f"Priority score: {urgency_score:.2f} / 1.00",
                        urg_colors.get(urgency, "#f8fafc"),
                    ),
                    unsafe_allow_html=True,
                )
                c4.markdown(
                    render_metric_card(
                        "Engine",
                        "RoBERTa AI" if model_used == "transformer" else "TF-IDF Fast",
                        "Logged to history",
                        "#c084fc",
                    ),
                    unsafe_allow_html=True,
                )

                st.write("")
                g1, g2 = st.columns(2)
                with g1:
                    conf_fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=confidence * 100,
                        number={"suffix": "%", "font": {"color": "#f8fafc"}},
                        title={"text": "Prediction Confidence", "font": {"color": "#cbd5e1", "size": 15}},
                        gauge={
                            "axis": {"range": [0, 100], "tickcolor": "#64748b"},
                            "bar": {"color": "#38bdf8"},
                            "bgcolor": "#1e293b",
                            "steps": [
                                {"range": [0, 50], "color": "rgba(148,163,184,0.12)"},
                                {"range": [50, 80], "color": "rgba(56,189,248,0.15)"},
                                {"range": [80, 100], "color": "rgba(56,189,248,0.28)"},
                            ],
                        },
                    ))
                    st.plotly_chart(style_plotly(conf_fig, height=235), width="stretch")

                with g2:
                    urg_bar_color = urg_colors.get(urgency, "#38bdf8")
                    urg_fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=urgency_score * 100,
                        number={"suffix": "%", "font": {"color": "#f8fafc"}},
                        title={"text": "Urgency Priority Score", "font": {"color": "#cbd5e1", "size": 15}},
                        gauge={
                            "axis": {"range": [0, 100], "tickcolor": "#64748b"},
                            "bar": {"color": urg_bar_color},
                            "bgcolor": "#1e293b",
                            "threshold": {"line": {"color": "#ef4444", "width": 3}, "thickness": 0.75, "value": 70},
                        },
                    ))
                    st.plotly_chart(style_plotly(urg_fig, height=235), width="stretch")

                with st.expander("🛠️ Technical Details (Preprocessed Text)"):
                    st.code(cleaned if cleaned else "(Empty after cleaning)", language="text")

# -------------------------------------------------------------
# TAB 2: Batch CSV Analysis
# -------------------------------------------------------------
with tab2:
    st.markdown("#### Analyze hundreds of complaints at once")
    st.caption("Upload your own CSV file or try our built-in sample complaints dataset in one click.")

    sample_df = pd.DataFrame({
        "ticket_id": ["T-101", "T-102", "T-103", "T-104", "T-105"],
        "complaint_text": [
            "Unauthorized charge on my account! Cancel immediately or I sue.",
            "My package arrived three days late and the box was crushed.",
            "Can someone please tell me where I can download my previous monthly statements?",
            "Your agent Michael was incredibly helpful and solved my problem in minutes!",
            "I have been waiting on the line for 45 minutes and no one is picking up.",
        ],
    })

    up_col, demo_col, dl_col = st.columns([2.5, 1.2, 1.3])
    uploaded_file = up_col.file_uploader("Upload CSV", type=["csv"], label_visibility="collapsed")
    use_sample = demo_col.button("✨ Try Sample CSV", width="stretch")
    dl_col.download_button(
        "📥 Template CSV",
        data=sample_df.to_csv(index=False).encode("utf-8"),
        file_name="sample_complaints_template.csv",
        mime="text/csv",
        width="stretch",
    )

    active_df: pd.DataFrame | None = None
    if use_sample:
        st.session_state["batch_input_df"] = sample_df
    if uploaded_file is not None:
        try:
            st.session_state["batch_input_df"] = pd.read_csv(uploaded_file)
        except Exception as exc:
            st.error(f"Could not read CSV file: {exc}")

    if "batch_input_df" in st.session_state:
        active_df = st.session_state["batch_input_df"]

    if active_df is not None and not active_df.empty:
        text_candidates = [
            col for col in active_df.columns
            if any(k in col.lower() for k in ["text", "complaint", "feedback", "review", "comment", "desc", "message"])
        ]
        default_col = text_candidates[0] if text_candidates else active_df.columns[0]

        sel_col, run_col = st.columns([3, 1.5])
        selected_col = sel_col.selectbox(
            "Complaint text column",
            options=list(active_df.columns),
            index=list(active_df.columns).index(default_col),
        )
        run_col.write("")
        run_col.write("")
        process_clicked = run_col.button("⚡ Analyze All Rows", type="primary", width="stretch")

        with st.expander(f"Preview uploaded data ({len(active_df)} rows)", expanded=False):
            st.dataframe(active_df.head(10), width="stretch")

        if process_clicked:
            progress_bar = st.progress(0.0)
            status_text = st.empty()

            texts = active_df[selected_col].fillna("").astype(str).tolist()
            total = len(texts)
            chunk_size = 25
            all_results: list[dict[str, Any]] = []

            for start_idx in range(0, total, chunk_size):
                chunk = texts[start_idx:start_idx + chunk_size]
                status_text.caption(f"Analyzing {start_idx + 1}–{min(start_idx + chunk_size, total)} of {total} rows...")
                all_results.extend(call_api_batch_predict(chunk))
                progress_bar.progress(min(1.0, (start_idx + len(chunk)) / max(1, total)))

            status_text.empty()
            progress_bar.empty()

            annotated_df = active_df.copy()
            annotated_df["sentiment"] = [r.get("sentiment", "Neutral") for r in all_results]
            annotated_df["confidence"] = [round(float(r.get("confidence", 0.0)), 4) for r in all_results]
            annotated_df["urgency"] = [r.get("urgency", "Low") for r in all_results]
            annotated_df["urgency_score"] = [round(float(r.get("urgency_score", 0.0)), 4) for r in all_results]
            annotated_df["model_used"] = [r.get("model_used", "N/A") for r in all_results]
            st.session_state["annotated_df"] = annotated_df

    if "annotated_df" in st.session_state:
        res_df = st.session_state["annotated_df"]
        st.divider()

        total_rows = len(res_df)
        high_cnt = int((res_df["urgency"] == "High").sum())
        neg_pct = float((res_df["sentiment"] == "Negative").mean() * 100) if total_rows else 0.0
        avg_c = float(res_df["confidence"].mean() * 100) if total_rows else 0.0

        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(render_metric_card("Processed", f"{total_rows:,}", "Total rows analyzed"), unsafe_allow_html=True)
        k2.markdown(render_metric_card("High Urgency", f"{high_cnt}", "Needs priority action", "#f87171"), unsafe_allow_html=True)
        k3.markdown(render_metric_card("Negative Share", f"{neg_pct:.1f}%", "Of uploaded batch", "#fbbf24"), unsafe_allow_html=True)
        k4.markdown(render_metric_card("Avg Confidence", f"{avg_c:.1f}%", "Model certainty", "#38bdf8"), unsafe_allow_html=True)

        st.write("")
        ch1, ch2 = st.columns(2)
        with ch1:
            sent_counts = res_df["sentiment"].value_counts().reset_index()
            sent_counts.columns = ["Sentiment", "Count"]
            fig_sent = px.pie(
                sent_counts,
                names="Sentiment",
                values="Count",
                title="Sentiment Split",
                color="Sentiment",
                color_discrete_map={"Negative": "#ef4444", "Neutral": "#f59e0b", "Positive": "#22c55e"},
                hole=0.52,
            )
            st.plotly_chart(style_plotly(fig_sent, height=310), width="stretch")

        with ch2:
            urg_counts = res_df["urgency"].value_counts().reset_index()
            urg_counts.columns = ["Urgency", "Count"]
            fig_urg = px.bar(
                urg_counts,
                x="Urgency",
                y="Count",
                color="Urgency",
                title="Urgency Breakdown",
                color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"},
            )
            st.plotly_chart(style_plotly(fig_urg, height=310), width="stretch")

        dl_header, dl_btn = st.columns([3, 1.5])
        dl_header.markdown("#### Annotated Results")
        dl_btn.download_button(
            label="💾 Download Results CSV",
            data=res_df.to_csv(index=False).encode("utf-8"),
            file_name="annotated_complaints_results.csv",
            mime="text/csv",
            type="primary",
            width="stretch",
        )
        st.dataframe(res_df, width="stretch", hide_index=True)

# -------------------------------------------------------------
# TAB 3: Analytics History
# -------------------------------------------------------------
with tab3:
    head_col, ref_col = st.columns([4, 1])
    head_col.markdown("#### Historical Complaint Trends")
    if ref_col.button("🔄 Refresh", width="stretch"):
        st.rerun()

    records, analytics = call_api_history(limit=500)

    if not records:
        st.info("No complaints logged yet. Analyze a complaint or upload a CSV in the first two tabs to see live trends here.")
    else:
        total = analytics.get("total_complaints", len(records))
        neg_ratio = analytics.get("negative_ratio", 0.0)
        high_urg_ratio = analytics.get("high_urgency_ratio", 0.0)
        avg_conf = analytics.get("average_confidence", 0.0)

        m1, m2, m3, m4 = st.columns(4)
        m1.markdown(render_metric_card("Total Logged", f"{total:,}", "All-time complaints"), unsafe_allow_html=True)
        m2.markdown(render_metric_card("Negative Rate", f"{neg_ratio * 100:.1f}%", "Negative share", "#f87171"), unsafe_allow_html=True)
        m3.markdown(render_metric_card("High Urgency", f"{high_urg_ratio * 100:.1f}%", "Escalation rate", "#fbbf24"), unsafe_allow_html=True)
        m4.markdown(render_metric_card("Avg Confidence", f"{avg_conf * 100:.1f}%", "Across all predictions", "#38bdf8"), unsafe_allow_html=True)

        history_df = pd.DataFrame(records)

        st.write("")
        f1, f2, f3 = st.columns([1.5, 1.5, 2])
        sent_filter = f1.multiselect(
            "Sentiment",
            options=["Negative", "Neutral", "Positive"],
            default=["Negative", "Neutral", "Positive"],
        )
        urg_filter = f2.multiselect(
            "Urgency",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
        )
        search_query = f3.text_input("Search complaints", placeholder="Filter by keyword...")

        filtered_df = history_df[
            history_df["sentiment"].isin(sent_filter) &
            history_df["urgency"].isin(urg_filter)
        ]
        if search_query.strip() and "text" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["text"].str.contains(search_query.strip(), case=False, na=False)]

        c_left, c_right = st.columns(2)
        with c_left:
            grouped = filtered_df.groupby(["sentiment", "urgency"]).size().reset_index(name="count")
            fig_grouped = px.bar(
                grouped,
                x="sentiment",
                y="count",
                color="urgency",
                barmode="group",
                title="Sentiment vs. Urgency",
                color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"},
            )
            st.plotly_chart(style_plotly(fig_grouped, height=320), width="stretch")

        with c_right:
            fig_box = px.box(
                filtered_df,
                x="sentiment",
                y="urgency_score",
                color="sentiment",
                title="Urgency Score Spread",
                color_discrete_map={"Negative": "#ef4444", "Neutral": "#f59e0b", "Positive": "#22c55e"},
            )
            st.plotly_chart(style_plotly(fig_box, height=320), width="stretch")

        st.markdown(f"**Showing {len(filtered_df)} of {len(history_df)} records**")
        display_cols = ["id", "sentiment", "urgency", "confidence", "urgency_score", "text", "created_at"]
        available_cols = [c for c in display_cols if c in filtered_df.columns]
        st.dataframe(filtered_df[available_cols], width="stretch", hide_index=True)
