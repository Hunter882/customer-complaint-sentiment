"""Script to generate a professional PowerPoint (.pptx) presentation for the team."""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    # Theme colors
    BG_COLOR = RGBColor(15, 23, 42)        # #0f172a
    CARD_BG = RGBColor(30, 41, 59)         # #1e293b
    ACCENT_BLUE = RGBColor(56, 189, 248)   # #38bdf8
    TEXT_WHITE = RGBColor(248, 250, 252)   # #f8fafc
    TEXT_MUTED = RGBColor(148, 163, 184)   # #94a3b8
    GREEN_COLOR = RGBColor(34, 197, 94)    # #22c55e

    def add_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, slide_num):
        # Header title
        tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(10), Inches(0.8))
        tf = tx_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = ACCENT_BLUE

        # Slide Number
        num_box = slide.shapes.add_textbox(Inches(11.2), Inches(0.5), Inches(1.5), Inches(0.5))
        np = num_box.text_frame.paragraphs[0]
        np.alignment = PP_ALIGN.RIGHT
        np.text = f"{slide_num} / 8"
        np.font.size = Pt(14)
        np.font.color.rgb = TEXT_MUTED

    # -------------------------------------------------------------
    # SLIDE 1: Title Slide
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    add_background(s1)

    tbox = s1.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.2))
    tf = tbox.text_frame
    p0 = tf.paragraphs[0]
    p0.text = "🛡️ Customer Complaint Sentiment Detection"
    p0.font.size = Pt(40)
    p0.font.bold = True
    p0.font.color.rgb = ACCENT_BLUE

    p1 = tf.add_paragraph()
    p1.text = "An End-to-End Modular AI System for 5-Person Engineering Teams"
    p1.font.size = Pt(22)
    p1.font.color.rgb = TEXT_WHITE
    p1.space_before = Pt(16)

    p2 = tf.add_paragraph()
    p2.text = "Dual-Model Architecture • Real-Time Urgency Triage • FastAPI & SQLite • Streamlit Visual Dashboard"
    p2.font.size = Pt(15)
    p2.font.color.rgb = TEXT_MUTED
    p2.space_before = Pt(24)

    # -------------------------------------------------------------
    # SLIDE 2: Objectives & Features
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    add_background(s2)
    add_header(s2, "🎯 Project Objectives & Core Features", 2)

    features = [
        ("Single Complaint Analysis", "Accepts customer feedback, returns Sentiment (Positive, Negative, Neutral), Confidence (0.0-1.0), and Urgency Priority (High, Medium, Low)."),
        ("Urgency Escalation Engine", "Automatically detects high-severity events: legal threats (sue, lawyer), security breaches, fraud, and account cancellations."),
        ("Batch CSV Ingestion", "Upload customer feedback CSVs, process in chunks with live progress tracking, visualize distributions, and export annotated results."),
        ("Audit Logging & SQLite History", "Persists every analyzed grievance with UTC timestamps for longitudinal KPIs, customer experience analytics, and auditability.")
    ]

    for idx, (title, desc) in enumerate(features):
        row = idx // 2
        col = idx % 2
        x = Inches(0.8 + col * 5.9)
        y = Inches(1.6 + row * 2.6)
        
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.6), Inches(2.3))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = RGBColor(51, 65, 85)
        
        ctf = card.text_frame
        ctf.margin_left = Inches(0.25)
        ctf.margin_top = Inches(0.2)
        cp0 = ctf.paragraphs[0]
        cp0.text = f"• {title}"
        cp0.font.size = Pt(18)
        cp0.font.bold = True
        cp0.font.color.rgb = ACCENT_BLUE
        
        cp1 = ctf.add_paragraph()
        cp1.text = desc
        cp1.font.size = Pt(13)
        cp1.font.color.rgb = TEXT_WHITE
        cp1.space_before = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 3: System Architecture
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    add_background(s3)
    add_header(s3, "🏗️ End-to-End System Architecture", 3)

    steps = [
        ("1. Ingestion", "Customer complaint via REST API or Streamlit"),
        ("2. Preprocessing", "src/data/preprocess.py: Regex cleaning, URL/HTML removal"),
        ("3. Model Pipeline", "src/models/predict.py: RoBERTa Transformer or TF-IDF Baseline"),
        ("4. Storage", "backend/database.py: SQLite transaction & indexing"),
        ("5. Dashboard", "frontend/app.py: Streamlit gauges, Plotly charts, CSV export")
    ]

    for idx, (title, desc) in enumerate(steps):
        y = Inches(1.5 + idx * 1.1)
        bar = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), y, Inches(11.3), Inches(0.9))
        bar.fill.solid()
        bar.fill.fore_color.rgb = CARD_BG
        bar.line.color.rgb = RGBColor(51, 65, 85)
        
        btf = bar.text_frame
        btf.margin_left = Inches(0.3)
        btf.margin_top = Inches(0.18)
        bp = btf.paragraphs[0]
        bp.text = f"{title}:  {desc}"
        bp.font.size = Pt(16)
        bp.font.color.rgb = TEXT_WHITE

    # -------------------------------------------------------------
    # SLIDE 4: Team Ownership Matrix
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    add_background(s4)
    add_header(s4, "👥 5-Person Team Ownership Matrix", 4)

    table_shape = s4.shapes.add_table(6, 4, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.0))
    table = table_shape.table
    table.columns[0].width = Inches(2.0)
    table.columns[1].width = Inches(2.6)
    table.columns[2].width = Inches(2.9)
    table.columns[3].width = Inches(4.2)

    headers = ["Teammate", "Role", "Primary File(s)", "Core Deliverables"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(14, 116, 144)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_WHITE

    rows_data = [
        ("Member 1", "Data Engineer", "src/data/preprocess.py", "Text cleaning, regex filters, normalization, edge-cases"),
        ("Member 2", "ML Engineer (Baseline)", "src/models/train.py", "TF-IDF + Logistic Regression, F1 reports, model artifact"),
        ("Member 3", "NLP Engineer (Inference)", "src/models/predict.py", "RoBERTa Transformer, baseline fallback, urgency scoring"),
        ("Member 4", "Backend Engineer", "backend/database.py & main.py", "SQLite schema, transactions, FastAPI REST endpoints"),
        ("Member 5", "Frontend Engineer", "frontend/app.py", "Streamlit 3-tab UI, batch CSV processor, Plotly charts")
    ]

    for row_idx, data in enumerate(rows_data):
        for col_idx, val in enumerate(data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(12)
            p.font.color.rgb = TEXT_WHITE

    # -------------------------------------------------------------
    # SLIDE 5: Member 1 - Preprocessing
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    add_background(s5)
    add_header(s5, "🧹 Member 1: Preprocessing & Data Cleaning", 5)

    c1 = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    c1.fill.solid()
    c1.fill.fore_color.rgb = CARD_BG
    c1.line.color.rgb = RGBColor(51, 65, 85)
    ctf1 = c1.text_frame
    ctf1.margin_left = Inches(0.3)
    p = ctf1.paragraphs[0]
    p.text = "Text Sanitization Pipeline"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    items1 = [
        "Lowercasing: Uniform lowercasing across vocabulary.",
        "URL Removal: Strips http://, https://, and www. links via precompiled regex.",
        "HTML Stripping: Removes raw tags (<...>) and markup fragments.",
        "Email Redaction: Normalizes emails to maintain privacy.",
        "Punctuation Translation: Replaces punctuation with whitespace to prevent token collisions.",
        "Whitespace Collapsing: Cleans multiple spaces, tabs, and newlines."
    ]
    for item in items1:
        ip = ctf1.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    c2 = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2))
    c2.fill.solid()
    c2.fill.fore_color.rgb = CARD_BG
    c2.line.color.rgb = RGBColor(51, 65, 85)
    ctf2 = c2.text_frame
    ctf2.margin_left = Inches(0.3)
    p = ctf2.paragraphs[0]
    p.text = "Defensive Edge-Case Handling"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    items2 = [
        "None & Non-String Guard: Converts numbers/objects safely or returns empty string.",
        "Empty String Protection: Returns immediately without raising downstream model errors.",
        "Memory DOS Prevention: Enforces MAX_TEXT_LENGTH threshold (10,000 characters).",
        "Deterministic Performance: Precompiled regex patterns ensure sub-millisecond execution.",
        "Unit Test Coverage: Verified across 4 specialized unit tests in test_api.py."
    ]
    for item in items2:
        ip = ctf2.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 6: Members 2 & 3 - ML Models & Urgency
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    add_background(s6)
    add_header(s6, "⚙️ Members 2 & 3: Dual Models & Urgency Engine", 6)

    m1_card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    m1_card.fill.solid()
    m1_card.fill.fore_color.rgb = CARD_BG
    m1_card.line.color.rgb = RGBColor(51, 65, 85)
    mtf1 = m1_card.text_frame
    mtf1.margin_left = Inches(0.3)
    p = mtf1.paragraphs[0]
    p.text = "Dual-Model Architecture"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    m_items = [
        "Primary DL Model: cardiffnlp/twitter-roberta-base-sentiment-latest for deep context.",
        "Baseline Model: Scikit-Learn TF-IDF (1-2 ngrams) + Logistic Regression with balanced weights.",
        "Saved Artifact: Model serialized to artifacts/baseline_model.joblib.",
        "Resilient Fallback: If transformer weights cannot be reached or are offline, system falls back to baseline with 0 downtime.",
        "Pre-Warmed Lifespan: Model warm-up during API startup ensures sub-150ms first-request latency."
    ]
    for item in m_items:
        ip = mtf1.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    m2_card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2))
    m2_card.fill.solid()
    m2_card.fill.fore_color.rgb = CARD_BG
    m2_card.line.color.rgb = RGBColor(51, 65, 85)
    mtf2 = m2_card.text_frame
    mtf2.margin_left = Inches(0.3)
    p = mtf2.paragraphs[0]
    p.text = "Urgency Triage Rules"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    urg_items = [
        "High Urgency (🚨): Legal action (sue, lawyer, attorney), security breach, unauthorized charge, stolen card, or severe negative feedback.",
        "Medium Urgency (⚠️): Delivery delays, wrong item, refund requests, broken product, billing questions.",
        "Low Urgency (🟢): Positive compliments, gratitude, general inquiries.",
        "Numerical Urgency Score: 0.0 to 1.0 continuous score combining sentiment polarity, model confidence, and keyword weights.",
        "Full API Integration: Exposes urgency + urgency_score in JSON output."
    ]
    for item in urg_items:
        ip = mtf2.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 7: Member 4 - Backend & Database
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    add_background(s7)
    add_header(s7, "🔌 Member 4: Backend REST API & Database Layer", 7)

    b1 = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    b1.fill.solid()
    b1.fill.fore_color.rgb = CARD_BG
    b1.line.color.rgb = RGBColor(51, 65, 85)
    btf1 = b1.text_frame
    btf1.margin_left = Inches(0.3)
    p = btf1.paragraphs[0]
    p.text = "SQLite Data Storage"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    db_items = [
        "Zero-Config Engine: Built-in SQLite database at backend/complaints.db.",
        "Indexed Columns: B-tree indexes on sentiment, urgency, and created_at.",
        "Batch Transaction Support: High-throughput batch insertion inside atomic transactions.",
        "Aggregations: Real-time queries for total complaints, % negative, % high urgency, and average confidence score.",
        "Row Factory: Dict-like row mapping for zero-overhead JSON serialization."
    ]
    for item in db_items:
        ip = btf1.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    b2 = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2))
    b2.fill.solid()
    b2.fill.fore_color.rgb = CARD_BG
    b2.line.color.rgb = RGBColor(51, 65, 85)
    btf2 = b2.text_frame
    btf2.margin_left = Inches(0.3)
    p = btf2.paragraphs[0]
    p.text = "FastAPI Endpoints"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    api_items = [
        "GET /health: Returns service health, database status, and model readiness.",
        "POST /predict: Evaluates a single complaint, persists record, returns sentiment + urgency.",
        "POST /predict/batch: Handles bulk arrays of complaints with aggregated summary stats.",
        "GET /history: Paginated complaint history with sentiment & urgency filters.",
        "Interactive Swagger: Auto-generated OpenAPI documentation at /docs."
    ]
    for item in api_items:
        ip = btf2.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 8: Member 5 - Frontend Dashboard & Verification
    # -------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    add_background(s8)
    add_header(s8, "💻 Member 5: Streamlit Dashboard & Testing", 8)

    f1 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    f1.fill.solid()
    f1.fill.fore_color.rgb = CARD_BG
    f1.line.color.rgb = RGBColor(51, 65, 85)
    ftf1 = f1.text_frame
    ftf1.margin_left = Inches(0.3)
    p = ftf1.paragraphs[0]
    p.text = "Streamlit 3-Tab UI"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    dash_items = [
        "Tab 1: Single Complaint: Live text box, example presets, visual gauges for confidence and urgency score.",
        "Tab 2: Batch CSV Upload: Drag-and-drop CSV, automatic column recognition, progress bar, sentiment donut chart, and annotated CSV download.",
        "Tab 3: Analytics History: KPI metric cards, grouped bar charts, sentiment-vs-urgency distributions, and searchable data table.",
        "Resilient Fallback: If FastAPI server is stopped, Streamlit falls back to direct in-memory prediction seamlessly."
    ]
    for item in dash_items:
        ip = ftf1.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    f2 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.6), Inches(5.2))
    f2.fill.solid()
    f2.fill.fore_color.rgb = CARD_BG
    f2.line.color.rgb = RGBColor(51, 65, 85)
    ftf2 = f2.text_frame
    ftf2.margin_left = Inches(0.3)
    p = ftf2.paragraphs[0]
    p.text = "Testing & Verification"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_BLUE

    test_items = [
        "Pytest Suite: All 17 automated tests passing in tests/test_api.py.",
        "End-to-End Test: Preprocessing, model inference, database persistence, and all HTTP endpoints.",
        "Run Tests: .\\.venv\\Scripts\\pytest.exe -v tests/test_api.py",
        "Run Backend: .\\.venv\\Scripts\\uvicorn.exe backend.main:app --reload --port 8000",
        "Run Dashboard: .\\.venv\\Scripts\\streamlit.exe run frontend/app.py"
    ]
    for item in test_items:
        ip = ftf2.add_paragraph()
        ip.text = f"• {item}"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_WHITE
        ip.space_before = Pt(8)

    # Save presentation
    output_path = Path(__file__).resolve().parent / "Customer_Complaint_Sentiment_System.pptx"
    prs.save(str(output_path))
    print(f"Presentation successfully saved to: {output_path}")

if __name__ == "__main__":
    create_deck()
