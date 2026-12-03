"""Main Streamlit Entrypoint — Customer Complaint Submission Portal.

Serves solely as the public-facing Customer Portal (powered by frontend/customer_portal.py).
For the internal Support Agent Triage & Analytics Portal, run:
    streamlit run frontend/agent_portal.py --server.port 8502
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is always in sys.path regardless of how Streamlit is launched
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.customer_portal import render_customer_portal

st.set_page_config(
    page_title="Customer Support & Feedback Portal",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

render_customer_portal()
