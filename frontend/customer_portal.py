"""Public-facing Customer Complaint Submission Portal.

Provides a clean, friendly interface exclusively for customers to submit
complaints or feedback without exposing internal AI scores, urgency triage,
or other customers' records.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.ui_shared import call_api_predict, check_api_health, inject_shared_css


def render_customer_portal() -> None:
    """Render the customer-only complaint submission experience."""
    inject_shared_css()
    backend_online = check_api_health()
    status_badge = "🟢 Support Desk Online" if backend_online else "🟢 Support Desk Ready"

    st.markdown(
        f"""
        <div class="hero-card customer-hero">
            <div>
                <h1 class="hero-title">💬 Customer Support & Feedback</h1>
                <p class="hero-subtitle">Tell us what happened and our care team will review your request right away.</p>
            </div>
            <div class="status-pill">{status_badge}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_form, col_info = st.columns([2.2, 1.0], gap="large")

    with col_form:
        st.markdown("#### Submit Your Complaint or Inquiry")
        with st.form("customer_complaint_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            category = c1.selectbox(
                "Topic",
                [
                    "Order / Delivery Issue",
                    "Billing / Refund",
                    "Account Security / Fraud",
                    "Product Quality / Defect",
                    "Technical Support",
                    "General Feedback",
                ],
            )
            order_ref = c2.text_input("Order or Account Ref (Optional)", placeholder="e.g. ORD-9821")

            complaint_text = st.text_area(
                "Describe your issue",
                height=160,
                placeholder="Please share what went wrong or how we can help you today...",
            )

            submitted = st.form_submit_button("📩 Submit to Support Team", type="primary", width="stretch")

        if submitted:
            if not complaint_text or not complaint_text.strip():
                st.warning("Please enter a short description of your issue before submitting.")
            else:
                prefix = f"[{category}" + (f" | Ref: {order_ref.strip()}" if order_ref.strip() else "") + "] "
                full_payload = f"{prefix}{complaint_text.strip()}"

                with st.spinner("Sending your message to our support team..."):
                    result = call_api_predict(full_payload)

                if result:
                    ticket_id = result.get("id")
                    ticket_label = f"Ticket #{ticket_id}" if ticket_id else "Received"
                    st.markdown(
                        f"""
                        <div class="action-banner action-low">
                            ✅ <strong>Thank you — your request has been logged ({ticket_label}).</strong><br>
                            Our customer care team has received your message and will follow up shortly.
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with col_info:
        st.markdown(
            """
            <div class="result-card">
                <div class="card-label">What Happens Next</div>
                <p style="color: #cbd5e1; font-size: 0.92rem; line-height: 1.6; margin-top: 0.5rem;">
                    1. <strong>Instant Logging:</strong> Your message gets a ticket reference immediately.<br><br>
                    2. <strong>Smart Routing:</strong> Urgent billing, security, or service issues are automatically prioritized.<br><br>
                    3. <strong>Care Team Review:</strong> A support specialist will review and respond to your case.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    st.set_page_config(
        page_title="Customer Support Portal",
        page_icon="💬",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    render_customer_portal()
