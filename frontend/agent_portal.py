"""Support Agent Triage & Analytics Portal.

Dedicated internal dashboard for customer care teams. Organizes incoming
customer complaints by urgency SLA:
- High Urgency: Handle immediately
- Medium Urgency: Handle after urgent cases
- Low Urgency: Handle within a few days

Includes customer callback phone numbers with direct click-to-call actions,
workflow status updates, Batch CSV analysis, and historical trend insights.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from backend.database import VALID_STATUSES
from frontend.ui_shared import (
    API_BASE_URL,
    call_api_batch_predict,
    call_api_history,
    call_api_predict,
    call_api_update_status,
    check_api_health,
    get_api_base_url,
    inject_shared_css,
    render_metric_card,
    style_plotly,
)

URGENCY_META = {
    "High": {
        "icon": "🚨",
        "title": "Handle Immediately",
        "sla": "Immediate Priority",
        "badge_class": "badge-red",
    },
    "Medium": {
        "icon": "⚠️",
        "title": "Handle After Urgent",
        "sla": "Same-Day Follow-Up",
        "badge_class": "badge-amber",
    },
    "Low": {
        "icon": "🟢",
        "title": "Handle Within a Few Days",
        "sla": "Standard Queue (2–3 Days)",
        "badge_class": "badge-green",
    },
}


def sanitize_tel_uri(phone: str) -> str:
    """Keep digits and leading + for valid tel: URI."""
    cleaned = re.sub(r"[^\d+]", "", phone or "")
    return cleaned


def render_ticket_card(rec: dict[str, Any]) -> str:
    """Render an HTML card for an incoming customer complaint with direct Call button."""
    rec_id = rec.get("id", "—")
    ref_id = rec.get("reference_id") or (f"TKT-{int(rec_id):03d}" if str(rec_id).isdigit() else "TKT-000")
    sentiment = rec.get("sentiment", "Neutral")
    urgency = rec.get("urgency", "Low")
    status_val = rec.get("status") or "Received"
    phone = (rec.get("phone_number") or "").strip()
    conf = float(rec.get("confidence", 0.0)) * 100
    urg_score = float(rec.get("urgency_score", 0.0))
    created = rec.get("created_at", "")
    text = html.escape(str(rec.get("text", "")))

    meta = URGENCY_META.get(urgency, URGENCY_META["Low"])
    sent_badge = "badge-red" if sentiment == "Negative" else "badge-amber" if sentiment == "Neutral" else "badge-green"
    sent_icon = "🔴" if sentiment == "Negative" else "🟡" if sentiment == "Neutral" else "🟢"

    phone_html = ""
    if phone:
        tel_href = sanitize_tel_uri(phone)
        safe_phone = html.escape(phone)
        phone_html = (
            f'<div style="margin-top: 0.75rem; display: flex; align-items: center; gap: 0.75rem; flex-wrap: wrap;">'
            f'  <span style="color: #cbd5e1; font-size: 0.88rem;">📞 <strong>Customer Phone:</strong> {safe_phone}</span>'
            f'  <a class="call-btn" href="tel:{tel_href}">📞 Call {safe_phone}</a>'
            f'</div>'
        )

    return (
        f'<div class="ticket-card urgency-{urgency}">'
        f'  <div class="ticket-meta">'
        f'    <span><strong>{html.escape(str(ref_id))}</strong> (ID #{rec_id}) &nbsp;·&nbsp; {created}</span>'
        f'    <div class="ticket-badges">'
        f'      <span class="pill-badge {meta["badge_class"]}">{meta["icon"]} {urgency} — {meta["title"]}</span>'
        f'      <span class="pill-badge {sent_badge}">{sent_icon} {sentiment} ({conf:.0f}%)</span>'
        f'      <span class="pill-badge badge-blue">Score: {urg_score:.2f}</span>'
        f'      <span class="pill-badge badge-purple">Status: {html.escape(status_val)}</span>'
        f'    </div>'
        f'  </div>'
        f'  <div style="color: #f1f5f9; font-size: 0.96rem; line-height: 1.5;">{text}</div>'
        f'  {phone_html}'
        f'</div>'
    )


def _render_triage_queue_body() -> None:
    """Render the live priority triage queue, KPI cards, callback buttons, and status updates."""
    records, analytics = call_api_history(limit=200)

    if not records:
        st.info("No complaints received yet. Submit one in the Customer Portal to see live priority triage here!")
        return

    high_list = [r for r in records if r.get("urgency") == "High"]
    med_list = [r for r in records if r.get("urgency") == "Medium"]
    low_list = [r for r in records if r.get("urgency") == "Low"]

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(render_metric_card("🚨 Immediate (High)", f"{len(high_list)}", "Handle right now", "#f87171"), unsafe_allow_html=True)
    k2.markdown(render_metric_card("⚠️ After Urgent (Med)", f"{len(med_list)}", "Same-day follow-up", "#fbbf24"), unsafe_allow_html=True)
    k3.markdown(render_metric_card("🟢 Standard (Low)", f"{len(low_list)}", "Handle in a few days", "#4ade80"), unsafe_allow_html=True)
    k4.markdown(render_metric_card("Negative Share", f"{analytics.get('negative_ratio', 0.0) * 100:.1f}%", f"Total: {analytics.get('total_complaints', len(records))}", "#38bdf8"), unsafe_allow_html=True)

    st.write("")
    bucket_filter = st.radio(
        "View Priority Queue",
        ["All (Urgent First)", "🚨 Urgent Only", "⚠️ Handle After Urgent", "🟢 Can Handle in Few Days"],
        horizontal=True,
        label_visibility="collapsed",
        key="agent_bucket_filter",
    )

    if bucket_filter == "🚨 Urgent Only":
        ordered_records = high_list
    elif bucket_filter == "⚠️ Handle After Urgent":
        ordered_records = med_list
    elif bucket_filter == "🟢 Can Handle in Few Days":
        ordered_records = low_list
    else:
        ordered_records = high_list + med_list + low_list

    if not ordered_records:
        st.success("No tickets currently in this priority bucket.")
        return

    for rec in ordered_records[:30]:
        st.markdown(render_ticket_card(rec), unsafe_allow_html=True)

        ref_id = rec.get("reference_id") or f"TKT-{int(rec['id']):03d}"
        current_status = rec.get("status") if rec.get("status") in VALID_STATUSES else "Received"
        u1, u2, u3 = st.columns([2.5, 1.5, 1.2])
        u1.caption(f"Update workflow status for `{ref_id}` (visible in Customer Track tab)")
        new_stat = u2.selectbox(
            f"Status for {ref_id}",
            list(VALID_STATUSES),
            index=list(VALID_STATUSES).index(current_status),
            key=f"sel_{ref_id}_{rec.get('id')}",
            label_visibility="collapsed",
        )
        if u3.button("Save Status", key=f"btn_{ref_id}_{rec.get('id')}", width="stretch"):
            if call_api_update_status(ref_id, new_stat):
                st.success(f"{ref_id} updated to {new_stat}.")
                st.rerun()
            else:
                st.error(f"Could not update {ref_id}.")


@st.fragment(run_every=3)
def _render_triage_queue_live() -> None:
    """Auto-refresh the Live Triage Queue every 3 seconds without reloading the whole page."""
    _render_triage_queue_body()


def render_agent_portal() -> None:
    """Render the Support Agent Triage & Analytics Dashboard."""
    inject_shared_css()
    api_url = get_api_base_url()
    backend_online = check_api_health()
    status_badge = "🟢 Live API Connected" if backend_online else "⚡ Direct DB Mode"

    with st.sidebar:
        st.markdown("### 🛡️ Agent Triage Desk")
        if backend_online:
            st.success(f"API Connected\n\n`{api_url}`")
        else:
            st.warning(
                "Direct DB Fallback Active\n\n"
                "To stream live tickets between deployed portals, ensure the FastAPI backend is reachable "
                "or set `API_BASE_URL` in Streamlit Secrets."
            )
        st.divider()
        st.markdown(
            "**Priority SLA Guide**\n"
            "- 🚨 **High:** Handle immediately\n"
            "- ⚠️ **Medium:** Handle after urgent cases\n"
            "- 🟢 **Low:** Handle within a few days"
        )
        st.divider()
        with st.expander("📞 How Direct Calling Works"):
            st.caption(
                "Clicking **Call** opens your system's `tel:` dialer (Windows Phone Link, Teams, or mobile dialer). "
                "For browser-embedded WebRTC calling in production, connect this action to Twilio Voice / Plivo."
            )
        with st.expander("👥 5-Person Team Modules"):
            st.markdown(
                "- **Data:** `data/preprocess.py`\n"
                "- **ML Baseline:** `ml/train.py`\n"
                "- **NLP & Urgency:** `nlp/predict.py`\n"
                "- **Backend API:** `backend/main.py`\n"
                "- **Customer UI:** `frontend/customer_portal.py`\n"
                "- **Agent UI:** `frontend/agent_portal.py`"
            )

    st.markdown(
        f"""
        <div class="hero-card">
            <div>
                <h1 class="hero-title">🛡️ Support Agent Triage Portal</h1>
                <p class="hero-subtitle">Real-time complaint queue prioritized by urgency SLA, customer callback dialing, and team analytics.</p>
            </div>
            <div class="status-pill">{status_badge}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_queue, tab_single, tab_batch, tab_insights = st.tabs([
        "🚨 Live Triage Queue",
        "🔍 Quick Test",
        "📂 Batch CSV Upload",
        "📊 Analytics & History",
    ])

    # ---------------------------------------------------------
    # TAB 1: Live Priority Triage Queue
    # ---------------------------------------------------------
    with tab_queue:
        q_head, q_sync, q_btn = st.columns([3.2, 1.3, 1.0])
        q_head.markdown("#### Incoming Customer Complaints (Sorted by Priority)")
        auto_sync = q_sync.toggle("⚡ Auto-Sync (3s)", value=True, key="agent_live_sync")
        if q_btn.button("🔄 Refresh Queue", type="primary", width="stretch"):
            st.rerun()

        if auto_sync:
            _render_triage_queue_live()
        else:
            _render_triage_queue_body()

    # ---------------------------------------------------------
    # TAB 2: Quick Agent Analyzer
    # ---------------------------------------------------------
    with tab_single:
        st.markdown("#### Test or Log a Complaint Directly")
        if "agent_draft" not in st.session_state:
            st.session_state["agent_draft"] = ""

        ex1, ex2, ex3 = st.columns(3)
        if ex1.button("🚨 Fraud / Scam Alert", width="stretch"):
            st.session_state["agent_draft"] = "I was scammed with an unauthorized $450 charge! Call me immediately or I will sue!"
        if ex2.button("⚠️ Delayed / Damaged", width="stretch"):
            st.session_state["agent_draft"] = "Package arrived three days late and broken. Please issue a refund."
        if ex3.button("🟢 General / Positive", width="stretch"):
            st.session_state["agent_draft"] = "Thank you for helping me update my billing address so quickly!"

        complaint_input = st.text_area(
            "Complaint text",
            key="agent_draft",
            height=120,
            label_visibility="collapsed",
            placeholder="Paste a customer message to inspect its sentiment, confidence, and SLA bucket...",
        )
        phone_opt = st.text_input("Optional Customer Callback Number", placeholder="e.g. +91 98765 43210")

        b_col, _ = st.columns([1.4, 3.6])
        if b_col.button("🚀 Analyze & Log", type="primary", width="stretch"):
            if not complaint_input or not complaint_input.strip():
                st.warning("Please enter text to analyze.")
            else:
                with st.spinner("Running NLP triage..."):
                    res = call_api_predict(complaint_input, phone_number=phone_opt.strip())
                if res:
                    urg = res.get("urgency", "Low")
                    meta = URGENCY_META.get(urg, URGENCY_META["Low"])
                    sent = res.get("sentiment", "Neutral")
                    conf = float(res.get("confidence", 0.0))
                    score = float(res.get("urgency_score", 0.0))
                    ref_no = res.get("reference_id") or f"TKT-{int(res.get('id', 0)):03d}"

                    banner_cls = "action-high" if urg == "High" else "action-medium" if urg == "Medium" else "action-low"
                    st.markdown(
                        f'<div class="action-banner {banner_cls}">{meta["icon"]} <strong>{urg} Urgency — {meta["title"]}</strong> ({meta["sla"]}) · <strong>{ref_no}</strong></div>',
                        unsafe_allow_html=True,
                    )
                    c1, c2, c3, c4 = st.columns(4)
                    c1.markdown(render_metric_card("Sentiment", sent, "Detected polarity"), unsafe_allow_html=True)
                    c2.markdown(render_metric_card("Confidence", f"{conf * 100:.1f}%", "Model certainty", "#38bdf8"), unsafe_allow_html=True)
                    c3.markdown(render_metric_card("Urgency Score", f"{score:.2f}", meta["sla"]), unsafe_allow_html=True)
                    c4.markdown(render_metric_card("Ticket", ref_no, "RoBERTa AI" if res.get("model_used") == "transformer" else "TF-IDF Fast"), unsafe_allow_html=True)

                    if phone_opt.strip():
                        tel_href = sanitize_tel_uri(phone_opt.strip())
                        st.markdown(
                            f'<a class="call-btn" href="tel:{tel_href}">📞 Call {html.escape(phone_opt.strip())}</a>',
                            unsafe_allow_html=True,
                        )

    # ---------------------------------------------------------
    # TAB 3: Batch CSV Upload
    # ---------------------------------------------------------
    with tab_batch:
        st.markdown("#### Bulk Triage from CSV")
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

        if use_sample:
            st.session_state["batch_input_df"] = sample_df
        if uploaded_file is not None:
            try:
                st.session_state["batch_input_df"] = pd.read_csv(uploaded_file)
            except Exception as exc:
                st.error(f"Could not read CSV file: {exc}")

        active_df = st.session_state.get("batch_input_df")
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
            if run_col.button("⚡ Analyze All Rows", type="primary", width="stretch"):
                progress_bar = st.progress(0.0)
                texts = active_df[selected_col].fillna("").astype(str).tolist()
                all_results: list[dict[str, Any]] = []
                for idx in range(0, len(texts), 25):
                    chunk = texts[idx:idx + 25]
                    all_results.extend(call_api_batch_predict(chunk))
                    progress_bar.progress(min(1.0, (idx + len(chunk)) / max(1, len(texts))))
                progress_bar.empty()

                annotated = active_df.copy()
                annotated["reference_id"] = [r.get("reference_id", "") for r in all_results]
                annotated["sentiment"] = [r.get("sentiment", "Neutral") for r in all_results]
                annotated["confidence"] = [round(float(r.get("confidence", 0.0)), 4) for r in all_results]
                annotated["urgency"] = [r.get("urgency", "Low") for r in all_results]
                annotated["sla_action"] = [URGENCY_META.get(r.get("urgency", "Low"), URGENCY_META["Low"])["title"] for r in all_results]
                annotated["urgency_score"] = [round(float(r.get("urgency_score", 0.0)), 4) for r in all_results]
                st.session_state["annotated_df"] = annotated

        if "annotated_df" in st.session_state:
            res_df = st.session_state["annotated_df"]
            ch1, ch2 = st.columns(2)
            with ch1:
                sc = res_df["sentiment"].value_counts().reset_index()
                sc.columns = ["Sentiment", "Count"]
                fig1 = px.pie(sc, names="Sentiment", values="Count", title="Sentiment Split", hole=0.5,
                              color="Sentiment", color_discrete_map={"Negative": "#ef4444", "Neutral": "#f59e0b", "Positive": "#22c55e"})
                st.plotly_chart(style_plotly(fig1, 300), width="stretch")
            with ch2:
                uc = res_df["urgency"].value_counts().reset_index()
                uc.columns = ["Urgency", "Count"]
                fig2 = px.bar(uc, x="Urgency", y="Count", color="Urgency", title="Priority SLA Distribution",
                              color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"})
                st.plotly_chart(style_plotly(fig2, 300), width="stretch")

            st.download_button(
                "💾 Download Annotated CSV",
                data=res_df.to_csv(index=False).encode("utf-8"),
                file_name="annotated_complaints_results.csv",
                mime="text/csv",
                type="primary",
            )
            st.dataframe(res_df, width="stretch", hide_index=True)

    # ---------------------------------------------------------
    # TAB 4: Analytics & History
    # ---------------------------------------------------------
    with tab_insights:
        records, analytics = call_api_history(limit=500)
        if not records:
            st.info("No historical records yet.")
        else:
            history_df = pd.DataFrame(records)
            f1, f2, f3 = st.columns([1.5, 1.5, 2])
            sent_filter = f1.multiselect("Sentiment", ["Negative", "Neutral", "Positive"], default=["Negative", "Neutral", "Positive"])
            urg_filter = f2.multiselect("Urgency", ["High", "Medium", "Low"], default=["High", "Medium", "Low"])
            search_q = f3.text_input("Search", placeholder="Filter by keyword...")

            filtered_df = history_df[
                history_df["sentiment"].isin(sent_filter) &
                history_df["urgency"].isin(urg_filter)
            ]
            if search_q.strip() and "text" in filtered_df.columns:
                filtered_df = filtered_df[filtered_df["text"].str.contains(search_q.strip(), case=False, na=False)]

            c_left, c_right = st.columns(2)
            with c_left:
                grouped = filtered_df.groupby(["sentiment", "urgency"]).size().reset_index(name="count")
                fig_g = px.bar(grouped, x="sentiment", y="count", color="urgency", barmode="group",
                               title="Sentiment vs. Urgency",
                               color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"})
                st.plotly_chart(style_plotly(fig_g, 310), width="stretch")
            with c_right:
                fig_b = px.box(filtered_df, x="sentiment", y="urgency_score", color="sentiment",
                               title="Urgency Score Spread",
                               color_discrete_map={"Negative": "#ef4444", "Neutral": "#f59e0b", "Positive": "#22c55e"})
                st.plotly_chart(style_plotly(fig_b, 310), width="stretch")

            cols = ["reference_id", "status", "urgency", "sentiment", "confidence", "phone_number", "text", "created_at"]
            st.dataframe(filtered_df[[c for c in cols if c in filtered_df.columns]], width="stretch", hide_index=True)


if __name__ == "__main__":
    st.set_page_config(
        page_title="Support Agent Triage Portal",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    render_agent_portal()
