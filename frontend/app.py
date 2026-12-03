"""Streamlit Dashboard for Customer Complaint Sentiment Detection System.

Features 3 intuitive tabs:
1. Single Complaint Analysis: Interactive text evaluation with confidence and urgency indicators.
2. Batch CSV Analysis: Bulk upload, batch processing, interactive Plotly visualizations, and CSV export.
3. Analytics History: Historical trends, KPIs, urgency distribution, and searchable complaint logs.
"""

from __future__ import annotations

import io
import os
import sys
from pathlib import Path

# Ensure project root is always in sys.path regardless of how Streamlit is launched
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from typing import Any
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

# Setup page layout and branding
st.set_page_config(
    page_title="Customer Complaint Sentiment & Urgency AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration constants
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def check_api_health() -> bool:
    """Check whether the FastAPI backend server is responsive."""
    try:
        res = requests.get(f"{API_BASE_URL}/health", timeout=1.5)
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

    # Direct fallback if backend API server is offline
    from backend.database import insert_complaint
    from nlp.predict import predict_sentiment

    pred = predict_sentiment(text)
    try:
        rec_id = insert_complaint(pred)
        pred["id"] = rec_id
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

    # Direct fallback
    from backend.database import insert_complaints_batch
    from nlp.predict import predict_sentiment

    results: list[dict[str, Any]] = []
    for t in texts:
        results.append(predict_sentiment(t))

    try:
        ids = insert_complaints_batch(results)
        for idx, r in enumerate(results):
            r["id"] = ids[idx] if idx < len(ids) else None
            r["created_at"] = "Just now"
    except Exception:
        pass

    return results


def call_api_history(limit: int = 200) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Retrieve historical records and summary analytics."""
    try:
        res = requests.get(f"{API_BASE_URL}/history?limit={limit}", timeout=3.0)
        if res.status_code == 200:
            data = res.json()
            return data.get("records", []), data.get("analytics", {})
    except Exception:
        pass

    # Direct DB fallback
    from backend.database import get_analytics_summary, get_history
    records = get_history(limit=limit)
    analytics = get_analytics_summary()
    return records, analytics


# -------------------------------------------------------------
# Sidebar
# -------------------------------------------------------------
st.sidebar.title("🛡️ Complaint AI Portal")
st.sidebar.markdown(
    """
    **Customer Complaint Sentiment & Urgency Detection**
    - ⚡ Scikit-Learn TF-IDF Baseline
    - 🤖 RoBERTa Hugging Face Transformer
    - 🚨 Multi-level Urgency Scoring
    - 🗄️ SQLite History & Analytics
    """
)

backend_online = check_api_health()
if backend_online:
    st.sidebar.success(f"🟢 Backend API: Online ({API_BASE_URL})")
else:
    st.sidebar.warning("🟡 Backend API: Offline (Running in Direct In-Memory Mode)")

st.sidebar.divider()
st.sidebar.info(
    "💡 **5-Person Team Architecture:**\n"
    "- Person 1: `preprocess.py`\n"
    "- Person 2: `train.py`\n"
    "- Person 3: `predict.py`\n"
    "- Person 4: `backend/main.py`\n"
    "- Person 5: `frontend/app.py`"
)

# -------------------------------------------------------------
# Main Application
# -------------------------------------------------------------
st.title("Customer Complaint Sentiment & Urgency AI System")
st.caption("Real-time sentiment classification, automated urgency escalation, and historical customer experience insights.")

tab1, tab2, tab3 = st.tabs([
    "🔍 Single Complaint Analysis",
    "📂 Batch CSV Analysis",
    "📊 Analytics & History"
])

# -------------------------------------------------------------
# TAB 1: Single Complaint Analysis
# -------------------------------------------------------------
with tab1:
    st.subheader("Analyze Customer Complaint")
    st.write("Input a customer grievance, review, or ticket to assess sentiment polarity, confidence score, and urgency level.")

    default_examples = [
        "Select an example complaint or type your own...",
        "Unauthorized transaction on my card for $450! This is fraudulent. Block my card immediately!",
        "The item arrived broken and customer support was rude. Need a refund now.",
        "Could you please confirm the estimated delivery time for order #4592?",
        "Thank you so much! Your technical agent resolved my problem in under 5 minutes. Amazing service!"
    ]
    selected_example = st.selectbox("Quick Test Examples:", default_examples)

    initial_text = ""
    if selected_example and selected_example != default_examples[0]:
        initial_text = selected_example

    complaint_input = st.text_area(
        "Enter Complaint Text:",
        value=initial_text,
        height=140,
        placeholder="Type or paste the customer complaint here..."
    )

    col_btn, _ = st.columns([1, 4])
    with col_btn:
        analyze_clicked = st.button("🚀 Analyze Complaint", type="primary", use_container_width=True)

    if analyze_clicked:
        if not complaint_input or not complaint_input.strip():
            st.error("⚠️ Please provide a non-empty complaint message.")
        else:
            with st.spinner("Analyzing complaint sentiment and urgency..."):
                result = call_api_predict(complaint_input)

            if result:
                sentiment = result.get("sentiment", "Neutral")
                confidence = float(result.get("confidence", 0.0))
                urgency = result.get("urgency", "Low")
                urgency_score = float(result.get("urgency_score", 0.0))
                model_used = result.get("model_used", "N/A")
                cleaned = result.get("cleaned_text", "")

                st.markdown("### Analysis Results")
                m1, m2, m3, m4 = st.columns(4)

                # Sentiment Metric
                sent_emoji = {"Positive": "🟢", "Negative": "🔴", "Neutral": "🟡"}.get(sentiment, "⚪")
                m1.metric("Sentiment", f"{sent_emoji} {sentiment}")

                # Confidence Metric
                m2.metric("Confidence Score", f"{confidence * 100:.1f}%")

                # Urgency Metric
                urg_emoji = {"High": "🚨", "Medium": "⚠️", "Low": "🟢"}.get(urgency, "⚪")
                m3.metric("Urgency Level", f"{urg_emoji} {urgency}", delta=f"Score: {urgency_score:.2f}")

                # Model Used Metric
                m4.metric("Model Engine", model_used.upper())

                # Visual Urgency and Confidence Gauges
                c_gauge1, c_gauge2 = st.columns(2)
                with c_gauge1:
                    conf_fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=confidence * 100,
                        domain={'x': [0, 1], 'y': [0, 1]},
                        title={'text': "Prediction Confidence (%)"},
                        gauge={
                            'axis': {'range': [0, 100]},
                            'bar': {'color': "#1f77b4"},
                            'steps': [
                                {'range': [0, 50], 'color': "#f0f2f6"},
                                {'range': [50, 80], 'color': "#d9e2ec"},
                                {'range': [80, 100], 'color': "#bcccdc"}
                            ]
                        }
                    ))
                    conf_fig.update_layout(height=240, margin=dict(l=20, r=20, t=40, b=20))
                    st.plotly_chart(conf_fig, use_container_width=True)

                with c_gauge2:
                    urg_color = "#e53e3e" if urgency == "High" else "#dd6b20" if urgency == "Medium" else "#38a169"
                    urg_fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=urgency_score * 100,
                        domain={'x': [0, 1], 'y': [0, 1]},
                        title={'text': "Urgency Priority Score (%)"},
                        gauge={
                            'axis': {'range': [0, 100]},
                            'bar': {'color': urg_color},
                            'threshold': {
                                'line': {'color': "red", 'width': 4},
                                'thickness': 0.75,
                                'value': 70
                            }
                        }
                    ))
                    urg_fig.update_layout(height=240, margin=dict(l=20, r=20, t=40, b=20))
                    st.plotly_chart(urg_fig, use_container_width=True)

                with st.expander("🛠️ View Normalized Preprocessed Text"):
                    st.code(cleaned if cleaned else "(Empty after cleaning)", language="text")

# -------------------------------------------------------------
# TAB 2: Batch CSV Analysis
# -------------------------------------------------------------
with tab2:
    st.subheader("Upload and Process Batch Complaints CSV")
    st.write("Upload a CSV file containing customer feedback or tickets for bulk analysis, visualization, and export.")

    # Provide downloadable template
    sample_df = pd.DataFrame({
        "ticket_id": ["T-101", "T-102", "T-103", "T-104", "T-105"],
        "complaint_text": [
            "Unauthorized charge on my account! Cancel immediately or I sue.",
            "My package arrived three days late and the box was crushed.",
            "Can someone please tell me where I can download my previous monthly statements?",
            "Your agent Michael was incredibly helpful and solved my problem in minutes!",
            "I have been waiting on the line for 45 minutes and no one is picking up."
        ]
    })
    csv_template = sample_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Download Sample CSV Template",
        data=csv_template,
        file_name="sample_complaints_template.csv",
        mime="text/csv"
    )

    uploaded_file = st.file_uploader("Upload CSV file:", type=["csv"])

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success(f"Loaded CSV successfully with {len(df)} rows.")

            # Identify candidate text columns
            text_candidates = [
                col for col in df.columns
                if any(k in col.lower() for k in ["text", "complaint", "feedback", "review", "comment", "desc", "message"])
            ]
            default_col = text_candidates[0] if text_candidates else df.columns[0]

            selected_col = st.selectbox(
                "Select the column containing the complaint text:",
                options=list(df.columns),
                index=list(df.columns).index(default_col)
            )

            st.dataframe(df.head(5), use_container_width=True)

            if st.button("⚡ Process All Rows", type="primary"):
                progress_bar = st.progress(0.0)
                status_text = st.empty()

                texts = df[selected_col].astype(str).tolist()
                total = len(texts)

                # Process in chunks of 25 for responsive UI updates
                chunk_size = 25
                all_results: list[dict[str, Any]] = []

                for start_idx in range(0, total, chunk_size):
                    chunk = texts[start_idx:start_idx + chunk_size]
                    status_text.text(f"Processing complaints {start_idx + 1} to {min(start_idx + chunk_size, total)} of {total}...")
                    chunk_preds = call_api_batch_predict(chunk)
                    all_results.extend(chunk_preds)
                    progress_bar.progress(min(1.0, (start_idx + len(chunk)) / total))

                status_text.text("Processing complete!")
                progress_bar.progress(1.0)

                # Append results to dataframe
                annotated_df = df.copy()
                annotated_df["sentiment"] = [r.get("sentiment", "Neutral") for r in all_results]
                annotated_df["confidence"] = [float(r.get("confidence", 0.0)) for r in all_results]
                annotated_df["urgency"] = [r.get("urgency", "Low") for r in all_results]
                annotated_df["urgency_score"] = [float(r.get("urgency_score", 0.0)) for r in all_results]
                annotated_df["model_used"] = [r.get("model_used", "N/A") for r in all_results]

                st.session_state["annotated_df"] = annotated_df

        except Exception as exc:
            st.error(f"Error parsing CSV file: {exc}")

    if "annotated_df" in st.session_state:
        res_df = st.session_state["annotated_df"]
        st.markdown("---")
        st.subheader("Batch Analysis Summary Charts")

        col_c1, col_c2, col_c3 = st.columns(3)

        with col_c1:
            sent_counts = res_df["sentiment"].value_counts().reset_index()
            sent_counts.columns = ["Sentiment", "Count"]
            color_map = {"Negative": "#e53e3e", "Neutral": "#ecc94b", "Positive": "#38a169"}
            fig_sent = px.pie(
                sent_counts,
                names="Sentiment",
                values="Count",
                title="Sentiment Breakdown",
                color="Sentiment",
                color_discrete_map=color_map,
                hole=0.4
            )
            fig_sent.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_sent, use_container_width=True)

        with col_c2:
            urg_counts = res_df["urgency"].value_counts().reset_index()
            urg_counts.columns = ["Urgency", "Count"]
            urg_map = {"High": "#e53e3e", "Medium": "#dd6b20", "Low": "#38a169"}
            fig_urg = px.bar(
                urg_counts,
                x="Urgency",
                y="Count",
                color="Urgency",
                title="Urgency Level Distribution",
                color_discrete_map=urg_map
            )
            fig_urg.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_urg, use_container_width=True)

        with col_c3:
            fig_conf = px.histogram(
                res_df,
                x="confidence",
                nbins=15,
                title="Confidence Score Distribution",
                color_discrete_sequence=["#3182ce"]
            )
            fig_conf.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_conf, use_container_width=True)

        st.subheader("Annotated Complaints Table")
        st.dataframe(res_df, use_container_width=True)

        # Download button for annotated CSV
        annotated_csv_bytes = res_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="💾 Download Annotated Complaints CSV",
            data=annotated_csv_bytes,
            file_name="annotated_complaints_results.csv",
            mime="text/csv",
            type="primary"
        )

# -------------------------------------------------------------
# TAB 3: Analytics History
# -------------------------------------------------------------
with tab3:
    st.subheader("Historical Analytics & Complaint Database")
    st.write("Aggregated trends and searchable history of all customer complaints logged in the system.")

    col_ref, _ = st.columns([1, 5])
    with col_ref:
        if st.button("🔄 Refresh History", use_container_width=True):
            st.rerun()

    records, analytics = call_api_history(limit=500)

    if not records:
        st.info("No complaint records logged yet. Analyze some complaints in Tab 1 or Tab 2 to populate historical analytics.")
    else:
        total = analytics.get("total_complaints", len(records))
        neg_ratio = analytics.get("negative_ratio", 0.0)
        high_urg_ratio = analytics.get("high_urgency_ratio", 0.0)
        avg_conf = analytics.get("average_confidence", 0.0)

        # Metric KPI cards
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Complaints Logged", f"{total:,}")
        k2.metric("Negative Ratio", f"{neg_ratio * 100:.1f}%")
        k3.metric("High Urgency Ratio", f"{high_urg_ratio * 100:.1f}%")
        k4.metric("Avg Prediction Confidence", f"{avg_conf * 100:.1f}%")

        history_df = pd.DataFrame(records)

        # Filters
        st.markdown("### Filter Database Records")
        f1, f2 = st.columns(2)
        with f1:
            sent_filter = st.multiselect(
                "Filter by Sentiment:",
                options=["Negative", "Neutral", "Positive"],
                default=["Negative", "Neutral", "Positive"]
            )
        with f2:
            urg_filter = st.multiselect(
                "Filter by Urgency:",
                options=["High", "Medium", "Low"],
                default=["High", "Medium", "Low"]
            )

        filtered_df = history_df[
            history_df["sentiment"].isin(sent_filter) &
            history_df["urgency"].isin(urg_filter)
        ]

        # Historical Visualizations
        ch1, ch2 = st.columns(2)
        with ch1:
            grouped = filtered_df.groupby(["sentiment", "urgency"]).size().reset_index(name="count")
            fig_grouped = px.bar(
                grouped,
                x="sentiment",
                y="count",
                color="urgency",
                barmode="group",
                title="Sentiment vs. Urgency Breakdown",
                color_discrete_map={"High": "#e53e3e", "Medium": "#dd6b20", "Low": "#38a169"}
            )
            fig_grouped.update_layout(height=340, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_grouped, use_container_width=True)

        with ch2:
            # Urgency score distribution box plot
            fig_box = px.box(
                filtered_df,
                x="sentiment",
                y="urgency_score",
                color="sentiment",
                title="Urgency Score Distribution by Sentiment",
                color_discrete_map={"Negative": "#e53e3e", "Neutral": "#ecc94b", "Positive": "#38a169"}
            )
            fig_box.update_layout(height=340, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_box, use_container_width=True)

        st.markdown(f"**Showing {len(filtered_df)} of {len(history_df)} complaints:**")
        display_cols = ["id", "sentiment", "urgency", "confidence", "urgency_score", "text", "model_used", "created_at"]
        available_cols = [c for c in display_cols if c in filtered_df.columns]
        st.dataframe(filtered_df[available_cols], use_container_width=True)
