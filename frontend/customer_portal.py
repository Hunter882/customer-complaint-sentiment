"""Public-facing Customer Complaint Submission & Tracking Portal.

Provides a clean interface exclusively for customers to:
1. Submit a complaint or feedback (with optional phone number for urgent callback)
   and automatically receive a simple sequential Ticket Number (e.g., TKT-001).
2. Track the live workflow status of their request using their Ticket Number,
   without exposing internal AI sentiment/urgency scores or other users' data.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.ui_shared import (
    call_api_lookup_reference,
    call_api_predict,
    check_api_health,
    inject_shared_css,
)

STATUS_STEPS = {
    "Received": (1, "📥 Received — Your complaint is logged and queued for review."),
    "In Review": (2, "👀 In Review — A support specialist is actively checking your case."),
    "Escalated": (2, "⚡ Escalated — Assigned to priority support for urgent resolution."),
    "Resolved": (3, "✅ Resolved — Your case has been resolved by our support team."),
}


def render_customer_portal() -> None:
    """Render the customer-only complaint submission and tracking experience."""
    inject_shared_css()
    backend_online = check_api_health()
    status_badge = "🟢 Support Desk Online" if backend_online else "🟡 Support Desk Standalone"

    st.markdown(
        f"""
        <div class="hero-card customer-hero">
            <div>
                <h1 class="hero-title">💬 Customer Support & Feedback</h1>
                <p class="hero-subtitle">Submit your issue to receive an instant Ticket Number, or track an existing request anytime.</p>
            </div>
            <div class="status-pill">{status_badge}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_submit, tab_track = st.tabs(["📩 Submit a Complaint", "🔎 Track Your Request"])

    # ---------------------------------------------------------
    # TAB 1: Submit Complaint
    # ---------------------------------------------------------
    with tab_submit:
        col_form, col_info = st.columns([2.2, 1.0], gap="large")

        with col_form:
            st.markdown("#### Tell Us What Happened")
            with st.form("customer_complaint_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                category = c1.selectbox(
                    "Topic",
                    [
                        "Order / Delivery Issue",
                        "Billing / Refund",
                        "Account Security / Fraud / Scam",
                        "Product Quality / Defect",
                        "Technical Support",
                        "General Feedback",
                    ],
                )
                phone_number = c2.text_input(
                    "Phone Number (Optional — for urgent callbacks)",
                    placeholder="e.g. +91 98765 43210",
                )

                complaint_text = st.text_area(
                    "Describe your issue",
                    height=155,
                    placeholder="Share what happened (e.g., scammed, unauthorized charge, delayed order)...",
                )

                submitted = st.form_submit_button("📩 Submit to Support Team", type="primary", width="stretch")

            if submitted:
                if not complaint_text or not complaint_text.strip():
                    st.warning("Please enter a short description of your issue before submitting.")
                else:
                    full_payload = f"[{category}] {complaint_text.strip()}"
                    clean_phone = phone_number.strip()

                    with st.spinner("Logging your request and generating Ticket Number..."):
                        result = call_api_predict(full_payload, phone_number=clean_phone)

                    if result:
                        ticket_no = result.get("reference_id") or (
                            f"TKT-{int(result['id']):03d}" if result.get("id") else "TKT-001"
                        )
                        st.session_state["last_ticket_id"] = ticket_no
                        callback_note = (
                            f"<br>📞 Callback number saved: <strong>{clean_phone}</strong>"
                            if clean_phone
                            else ""
                        )
                        st.markdown(
                            f"""
                            <div class="action-banner action-low">
                                ✅ <strong>Thank you! Your request has been logged.</strong><br>
                                🎫 <strong>Your Ticket Number:</strong> <code style="font-size: 1.05rem;">{ticket_no}</code>
                                {callback_note}<br>
                                <span style="font-size: 0.88rem; opacity: 0.9;">Save this Ticket Number to check your progress anytime in the <strong>Track Your Request</strong> tab.</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

        with col_info:
            st.markdown(
                """
                <div class="result-card">
                    <div class="card-label">How It Works</div>
                    <p style="color: #cbd5e1; font-size: 0.92rem; line-height: 1.65; margin-top: 0.5rem;">
                        1. <strong>Auto Ticket Number:</strong> You get a simple ID like <code>TKT-001</code> immediately.<br><br>
                        2. <strong>Urgent Callback:</strong> Add your phone number if you were scammed or need an immediate call back.<br><br>
                        3. <strong>Live Tracking:</strong> Switch to <strong>Track Your Request</strong> anytime to see your progress.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ---------------------------------------------------------
    # TAB 2: Track Request Status
    # ---------------------------------------------------------
    with tab_track:
        st.markdown("#### Check Your Complaint Progress")
        st.caption("Enter the Ticket Number shown when you submitted your complaint (for example: `TKT-001` or `1`).")

        default_lookup = st.session_state.get("last_ticket_id", "")
        t_col1, t_col2 = st.columns([3, 1.2])
        lookup_input = t_col1.text_input(
            "Ticket Number",
            value=default_lookup,
            placeholder="e.g. TKT-001",
            label_visibility="collapsed",
        )
        check_clicked = t_col2.button("🔎 Check Status", type="primary", width="stretch")

        if check_clicked or (default_lookup and lookup_input == default_lookup):
            if not lookup_input.strip():
                st.warning("Please enter a Ticket Number.")
            else:
                ticket_info = call_api_lookup_reference(lookup_input.strip())
                if ticket_info is None:
                    st.error(f"No ticket found matching `{lookup_input.strip()}`. Please check your Ticket Number and try again.")
                else:
                    status_val = ticket_info.get("status", "Received")
                    step_num, step_msg = STATUS_STEPS.get(status_val, STATUS_STEPS["Received"])
                    ref_display = ticket_info.get("reference_id", lookup_input.strip().upper())
                    submitted_at = ticket_info.get("created_at", "")

                    st.markdown(
                        f"""
                        <div class="result-card" style="margin-top: 0.75rem;">
                            <div class="card-label">Ticket Status · {ref_display}</div>
                            <div class="card-value" style="color: #38bdf8;">{status_val}</div>
                            <div class="card-sub" style="margin-top: 0.5rem; font-size: 0.94rem; color: #e2e8f0;">{step_msg}</div>
                            <div class="card-sub" style="margin-top: 0.65rem;">Submitted: {submitted_at} UTC</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.progress(step_num / 3.0)


if __name__ == "__main__":
    st.set_page_config(
        page_title="Customer Support & Feedback Portal",
        page_icon="💬",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    render_customer_portal()
