# 🛡️ Customer Complaint Sentiment Detection System

A modular, production-ready AI system designed for a **5-person development team** to detect sentiment and prioritize urgency for customer complaints in real-time and in batch.

---

## 👥 5-Person Team Ownership & Architecture

This repository is strictly modularized so 5 teammates can work concurrently without merge conflicts:

| Teammate | Focus Area | Primary File(s) | Description |
|---|---|---|---|
| **Member 1: Data Engineer** | Preprocessing & Ingestion | `data/preprocess.py` | Text normalization, HTML/URL stripping, punctuation handling, edge cases. |
| **Member 2: ML Engineer (Baseline)** | Baseline Modeling & Training | `ml/train.py` | Scikit-learn TF-IDF + Logistic Regression training, F1 evaluation, pipeline serialization. |
| **Member 3: NLP Engineer (Inference)** | Transformer & Urgency Logic | `nlp/predict.py` | Pretrained Hugging Face Transformer integration with baseline fallback and urgency scoring. |
| **Member 4: Backend Engineer** | REST API & Database Layer | `backend/database.py`, `backend/main.py` | SQLite persistence, FastAPI endpoints (`/health`, `/predict`, `/predict/batch`, `/history`). |
| **Member 5: Frontend Engineer** | Dashboard UI & Visualizations | `frontend/app.py` | Streamlit dashboard with Single Analysis, Batch CSV upload, and Analytics History tabs. |

---

## 🚀 Key Features

1. **Single Complaint Real-Time Analysis:**
   - Sentiment classification: `Positive`, `Negative`, `Neutral`.
   - Confidence score: `0.0` to `1.0`.
   - Urgency Level: `High`, `Medium`, `Low` with numerical urgency score.
   - Cleaned text inspection & visual gauge charts.

2. **Batch CSV Processing & Export:**
   - Upload CSV files with auto-detection of text columns.
   - Progress tracking and chunked processing.
   - Interactive Plotly visualizations (sentiment donut chart, urgency bar chart, confidence histogram).
   - Instant download of annotated CSV.

3. **Database Logging & Historical Analytics:**
   - Zero-configuration SQLite database (`backend/complaints.db`).
   - Automated timestamps and indexed queries.
   - KPI metrics: Total logged complaints, negative ratio, high-urgency ratio, average confidence.
   - Multi-attribute filtering (sentiment, urgency) with interactive comparison charts.

4. **Dual Model Pipeline with Resilient Fallback:**
   - **Primary Model:** Hugging Face Transformer (`cardiffnlp/twitter-roberta-base-sentiment-latest`).
   - **Baseline Model:** Scikit-Learn TF-IDF (1-2 ngrams) + Balanced Logistic Regression.
   - If Hugging Face weights cannot be fetched or are offline, the system cleanly falls back to the baseline model without disruption.

---

## 📂 Repository Structure

```text
customer_complaint_sentiment/
├── .gitignore
├── README.md
├── requirements.txt
├── artifacts/
│   └── baseline_model.joblib          # Trained baseline model artifact
├── data/
│   ├── __init__.py
│   └── preprocess.py                  # Member 1: Text cleaning & normalization
├── ml/
│   ├── __init__.py
│   └── train.py                       # Member 2: Scikit-learn baseline training
├── nlp/
│   ├── __init__.py
│   └── predict.py                     # Member 3: Transformer + urgency inference
├── backend/
│   ├── __init__.py
│   ├── database.py                    # Member 4: SQLite schema & analytics
│   └── main.py                        # Member 4: FastAPI REST endpoints
├── frontend/
│   ├── __init__.py
│   ├── ui_shared.py                   # Shared styling, API & fallback helpers
│   ├── customer_portal.py             # Customer-only complaint submission portal
│   ├── agent_portal.py                # Support Agent priority triage & analytics portal
│   └── app.py                         # Main Streamlit entrypoint (Customer Portal)
└── tests/
    ├── __init__.py
    └── test_api.py                    # Pytest suite covering all modules
```

---

## 🛠️ Getting Started & Installation

### 1. Prerequisites
- Python 3.10, 3.11, or newer
- Git

### 2. Clone Repository & Setup Virtual Environment
```bash
# Clone the repository
git clone <repo-url>
cd customer_complaint_sentiment

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🧪 Model Training & Verification

To train and evaluate the baseline TF-IDF + Logistic Regression model:
```bash
python -m src.models.train
```
This script computes validation F1-scores, displays a full classification report, and saves the artifact to `artifacts/baseline_model.joblib`.

---

## 🚦 Running Tests

Execute the complete test suite with `pytest`:
```bash
pytest -v tests/test_api.py
```

All unit and integration tests cover:
- Text preprocessing & edge cases (empty strings, HTML, URLs, long text)
- Urgency scoring rules and keyword escalation
- SQLite transactions and analytics aggregations
- FastAPI endpoints (`/health`, `/predict`, `/predict/batch`, `/history`)
- Error validation (HTTP 400 on empty text, HTTP 422 on malformed payloads)

---

## 🖥️ Running the Application

### Step 1: Start the FastAPI Backend
```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
- Interactive API Docs (Swagger UI): `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### Step 2: Run / Deploy the Customer & Agent Portals
**Customer Complaint Portal (Deployed on Streamlit Cloud — Entrypoint: `frontend/app.py`):**
- Already deployed at `customersentimentdetectionsystem.streamlit.app` from `frontend/app.py`.

**Support Agent Triage & Analytics Portal (`frontend/agent_portal.py`):**
- Run locally on port `8502`:
```bash
streamlit run frontend/agent_portal.py --server.port 8502
```
- Or deploy directly on Streamlit Community Cloud by setting the main file path to `frontend/agent_portal.py`.

> **Note:** Both the deployed Customer Portal and Agent Portal synchronize continuously through the FastAPI backend (`API_BASE_URL` via environment variable, Streamlit Secrets, or `frontend/live_backend.json`) and SQLite database (`backend/complaints.db`).

---

## 📡 REST API Reference

### `GET /health`
Returns service readiness, database connectivity, and model status.

### `POST /predict`
Analyzes a single customer complaint.
**Request Body:**
```json
{
  "text": "Unauthorized charge of $300 on my account! Cancel my card immediately."
}
```
**Response (200 OK):**
```json
{
  "id": 1,
  "text": "Unauthorized charge of $300 on my account! Cancel my card immediately.",
  "cleaned_text": "unauthorized charge of 300 on my account cancel my card immediately",
  "sentiment": "Negative",
  "confidence": 0.9421,
  "urgency": "High",
  "urgency_score": 0.8855,
  "model_used": "baseline_tfidf",
  "created_at": "2026-11-24 04:30:00"
}
```

### `POST /predict/batch`
Analyzes a batch of customer complaints.
**Request Body:**
```json
{
  "texts": [
    "Package arrived broken and late.",
    "Thank you for the quick refund!",
    "Where is the branch located?"
  ]
}
```

### `GET /history?limit=100&sentiment=Negative&urgency=High`
Fetches historical records with query filters and overall analytical summary metrics.
