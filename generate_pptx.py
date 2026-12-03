"""Generate the mandatory 12-slide group presentation for Customer Complaint Sentiment Detection System."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent
OUT_PPTX = PROJECT_ROOT / "Customer_Complaint_Sentiment_System.pptx"

MOCKUP_DIR = Path(
    r"C:\Users\adity\.gemini\antigravity\brain\d45cb1bc-e529-453d-9777-37b240a56e56\scratch\pptx_assets"
)
MOCKUP_DIR.mkdir(parents=True, exist_ok=True)

RAW_CUSTOMER_DESKTOP = Path(
    r"C:\Users\adity\.gemini\antigravity\brain\d45cb1bc-e529-453d-9777-37b240a56e56\browser_evidence\760a7f16-2d70-415c-88e6-eba80331a4af\final_step_10.png"
)
RAW_CUSTOMER_MOBILE = Path(
    r"C:\Users\adity\.gemini\antigravity\brain\d45cb1bc-e529-453d-9777-37b240a56e56\browser_evidence\ade2adcf-4998-4ea8-a418-ce5ee8e56c21\final_step_14.png"
)
RAW_AGENT_MOBILE = Path(
    r"C:\Users\adity\.gemini\antigravity\brain\d45cb1bc-e529-453d-9777-37b240a56e56\browser_evidence\13831d41-17cf-4860-ac77-9536d3fcb96c\final_step_22.png"
)

# Palette
C_BG = RGBColor(11, 17, 32)         # #0b1120
C_SURFACE = RGBColor(19, 28, 49)    # #131c31
C_CARD = RGBColor(26, 37, 60)       # #1a253c
C_CODE_BG = RGBColor(13, 21, 38)    # #0d1526
C_BORDER = RGBColor(45, 62, 92)     # #2d3e5c
C_CYAN = RGBColor(56, 189, 248)     # #38bdf8
C_TEAL = RGBColor(45, 212, 191)     # #2dd4bf
C_GREEN = RGBColor(74, 222, 128)    # #4ade80
C_AMBER = RGBColor(251, 191, 36)    # #fbbf24
C_RED = RGBColor(248, 113, 113)     # #f87171
C_PURPLE = RGBColor(192, 132, 252)  # #c084fc
C_WHITE = RGBColor(248, 250, 252)   # #f8fafc
C_LIGHT = RGBColor(226, 232, 240)   # #e2e8f0
C_MUTED = RGBColor(148, 163, 184)   # #94a3b8

FONT_FAMILY = "Segoe UI"
MONO_FONT = "Consolas"


def _round_paste(canvas: Image.Image, src: Image.Image, box: tuple[int, int, int, int], radius: int) -> None:
    """Resize src to box (x, y, w, h) and composite cleanly with rounded corners."""
    x, y, w, h = box
    resized = src.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    canvas.paste(resized, (x, y), mask)


def create_device_mockups() -> tuple[Path, Path, Path]:
    """Build high-resolution Laptop and Smartphone frame mockups from live captured screenshots."""
    laptop_out = MOCKUP_DIR / "laptop_customer_desktop.png"
    phone_cust_out = MOCKUP_DIR / "phone_customer_mobile.png"
    phone_agent_out = MOCKUP_DIR / "phone_agent_mobile.png"

    scr_desktop = Image.open(RAW_CUSTOMER_DESKTOP)
    lw, lh = 1560, 1020
    laptop = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(laptop)
    draw.rounded_rectangle([85, 16, lw - 85, lh - 96], radius=34, fill=(30, 41, 59, 255), outline=(71, 85, 105, 255), width=4)
    draw.ellipse([lw // 2 - 7, 29, lw // 2 + 7, 43], fill=(56, 189, 248, 220))
    _round_paste(laptop, scr_desktop, (115, 56, lw - 230, lh - 180), radius=14)
    draw.rounded_rectangle([14, lh - 96, lw - 14, lh - 46], radius=16, fill=(71, 85, 105, 255), outline=(100, 116, 139, 255), width=2)
    draw.rounded_rectangle([lw // 2 - 110, lh - 96, lw // 2 + 110, lh - 78], radius=8, fill=(51, 65, 85, 255))
    laptop.save(laptop_out)

    def build_phone(src_path: Path, dst_path: Path, border_accent: tuple[int, int, int, int]) -> None:
        scr = Image.open(src_path)
        pw, ph = 460, 960
        phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(phone)
        d.rounded_rectangle([8, 8, pw - 8, ph - 8], radius=58, fill=(24, 33, 52, 255), outline=border_accent, width=5)
        _round_paste(phone, scr, (28, 62, pw - 56, ph - 94), radius=34)
        d.rounded_rectangle([pw // 2 - 56, 26, pw // 2 + 56, 46], radius=10, fill=(11, 17, 32, 255))
        phone.save(dst_path)

    build_phone(RAW_CUSTOMER_MOBILE, phone_cust_out, (45, 212, 191, 220))
    build_phone(RAW_AGENT_MOBILE, phone_agent_out, (56, 189, 248, 220))

    return laptop_out, phone_cust_out, phone_agent_out


def add_bg(slide) -> None:
    """Apply dark background and top accent stripe."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_BG
    bg.line.fill.background()

    top_strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.06))
    top_strip.fill.solid()
    top_strip.fill.fore_color.rgb = C_CYAN
    top_strip.line.fill.background()


def add_header(slide, badge: str, title: str, slide_num: int, total: int = 12, accent: RGBColor = C_CYAN) -> None:
    """Add consistent section pill, title header, divider line, and footer."""
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(0.28), Inches(2.15), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = C_CARD
    pill.line.color.rgb = accent
    pill.line.width = Pt(1.2)
    ptf = pill.text_frame
    ptf.margin_left = Inches(0.06)
    ptf.margin_right = Inches(0.06)
    ptf.margin_top = Inches(0.02)
    ptf.margin_bottom = Inches(0.02)
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pp.text = badge.upper()
    pp.font.name = FONT_FAMILY
    pp.font.size = Pt(10)
    pp.font.bold = True
    pp.font.color.rgb = accent

    tbox = slide.shapes.add_textbox(Inches(2.88), Inches(0.20), Inches(9.8), Inches(0.62))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_top = Inches(0.04)
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_FAMILY
    p.font.size = Pt(23)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.95), Inches(12.13), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = C_BORDER
    line.line.fill.background()

    fbox = slide.shapes.add_textbox(Inches(0.6), Inches(7.10), Inches(9.2), Inches(0.28))
    fp = fbox.text_frame.paragraphs[0]
    fp.text = "Customer Complaint Sentiment Detection & Triage System  |  github.com/Hunter882/customer-complaint-sentiment"
    fp.font.name = FONT_FAMILY
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = C_MUTED

    nbox = slide.shapes.add_textbox(Inches(11.3), Inches(7.10), Inches(1.43), Inches(0.28))
    np = nbox.text_frame.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    np.text = f"{slide_num} / {total}"
    np.font.name = FONT_FAMILY
    np.font.size = Pt(10)
    np.font.bold = True
    np.font.color.rgb = accent


def add_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: RGBColor = C_SURFACE,
    border: RGBColor = C_BORDER,
    accent_bar: RGBColor | None = None,
) -> object:
    """Create a rounded container card with optional top color stripe."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = border
    card.line.width = Pt(1.0)
    if accent_bar is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.14), Inches(y + 0.02), Inches(w - 0.28), Inches(0.05))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_bar
        bar.line.fill.background()
    return card


def add_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    heading: str | None,
    items: Iterable[tuple[str, str]],
    *,
    heading_color: RGBColor = C_CYAN,
    heading_size: int = 14,
    body_size: int = 11.2,
    space_after: int = 6,
) -> None:
    """Render a section heading plus structured bold-lead bullet items."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    first = True
    if heading:
        p = tf.paragraphs[0]
        p.text = heading
        p.font.name = FONT_FAMILY
        p.font.size = Pt(heading_size)
        p.font.bold = True
        p.font.color.rgb = heading_color
        p.space_after = Pt(space_after + 2)
        first = False

    for lead, body in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(space_after)
        if lead:
            r1 = p.add_run()
            r1.text = f"▪  {lead}: " if body else f"▪  {lead}"
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(body_size)
            r1.font.bold = True
            r1.font.color.rgb = C_WHITE
        if body:
            r2 = p.add_run()
            r2.text = body if lead else f"▪  {body}"
            r2.font.name = FONT_FAMILY
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = C_LIGHT


def add_kpi_tile(slide, x: float, y: float, w: float, h: float, value: str, label: str, sub: str, accent: RGBColor) -> None:
    """Create a prominent stat KPI tile."""
    add_card(slide, x, y, w, h, fill=C_CARD, border=accent, accent_bar=accent)
    tb = slide.shapes.add_textbox(Inches(x + 0.12), Inches(y + 0.16), Inches(w - 0.24), Inches(h - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True

    p_val = tf.paragraphs[0]
    p_val.alignment = PP_ALIGN.CENTER
    p_val.text = value
    p_val.font.name = FONT_FAMILY
    p_val.font.size = Pt(23)
    p_val.font.bold = True
    p_val.font.color.rgb = accent
    p_val.space_after = Pt(2)

    p_lbl = tf.add_paragraph()
    p_lbl.alignment = PP_ALIGN.CENTER
    p_lbl.text = label
    p_lbl.font.name = FONT_FAMILY
    p_lbl.font.size = Pt(11.5)
    p_lbl.font.bold = True
    p_lbl.font.color.rgb = C_WHITE
    p_lbl.space_after = Pt(2)

    p_sub = tf.add_paragraph()
    p_sub.alignment = PP_ALIGN.CENTER
    p_sub.text = sub
    p_sub.font.name = FONT_FAMILY
    p_sub.font.size = Pt(9.5)
    p_sub.font.color.rgb = C_MUTED


def build_deck() -> Path:
    """Build the 12-slide mandatory group presentation and save to OUT_PPTX."""
    laptop_png, phone_cust_png, phone_agent_png = create_device_mockups()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_bg(s1)

    add_card(s1, 0.70, 0.65, 11.93, 3.25, fill=C_SURFACE, border=C_CYAN, accent_bar=C_TEAL)

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.10), Inches(0.98), Inches(3.85), Inches(0.36))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_CARD
    badge.line.color.rgb = C_TEAL
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "MAJOR / GROUP PROJECT PRESENTATION"
    bp.font.name = FONT_FAMILY
    bp.font.size = Pt(10.5)
    bp.font.bold = True
    bp.font.color.rgb = C_TEAL

    tb1 = s1.shapes.add_textbox(Inches(1.10), Inches(1.48), Inches(11.1), Inches(2.25))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p_t = tf1.paragraphs[0]
    p_t.text = "Customer Complaint Sentiment Detection\n& Real-Time Agent Triage System"
    p_t.font.name = FONT_FAMILY
    p_t.font.size = Pt(34)
    p_t.font.bold = True
    p_t.font.color.rgb = C_WHITE

    p_sub = tf1.add_paragraph()
    p_sub.text = "Dual-Model NLP Inference (RoBERTa + TF-IDF)  •  Automated Urgency SLA Prioritization  •  Split Streamlit Cloud Portals"
    p_sub.font.name = FONT_FAMILY
    p_sub.font.size = Pt(14)
    p_sub.font.color.rgb = C_CYAN
    p_sub.space_before = Pt(12)

    # Mandatory Group / Academic Details Cards (Slide 1)
    add_card(s1, 0.70, 4.15, 7.15, 2.75, fill=C_SURFACE, border=C_BORDER, accent_bar=C_CYAN)
    add_bullets(
        s1, 0.90, 4.30, 6.75, 2.50,
        "Group Members & University Roll Numbers",
        [
            ("Member 1 (Data Preprocessing — data/)", "[Aditya / Student Name 1]   |   Roll No: [Univ. Roll No. 1]"),
            ("Member 2 (ML Baseline — ml/)", "[Student Name 2]   |   Roll No: [Univ. Roll No. 2]"),
            ("Member 3 (NLP & Urgency — nlp/)", "[Student Name 3]   |   Roll No: [Univ. Roll No. 3]"),
            ("Member 4 (Backend API & DB — backend/)", "[Student Name 4]   |   Roll No: [Univ. Roll No. 4]"),
            ("Member 5 (Frontend Portals — frontend/)", "[Student Name 5]   |   Roll No: [Univ. Roll No. 5]"),
        ],
        heading_color=C_CYAN,
        heading_size=13.5,
        body_size=11,
        space_after=6,
    )

    add_card(s1, 8.05, 4.15, 4.58, 2.75, fill=C_CARD, border=C_TEAL, accent_bar=C_TEAL)
    add_bullets(
        s1, 8.23, 4.30, 4.22, 2.50,
        "Department & Supervisor Details",
        [
            ("Department", "[Computer Science & Engineering / Dept.]"),
            ("Supervised By", "[Prof. / Dr. Supervisor Name]"),
            ("Designation", "[Assistant / Associate Professor]"),
            ("Repository", "Hunter882/customer-complaint-sentiment"),
            ("Live Portals", "Customer & Agent Apps (Streamlit Cloud)"),
        ],
        heading_color=C_TEAL,
        heading_size=13.5,
        body_size=10.8,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 2: INTRODUCTION
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_bg(s2)
    add_header(s2, "Slide 2", "Introduction — Automated Complaint Triage & System Overview", 2, accent=C_CYAN)

    add_card(s2, 0.60, 1.20, 12.13, 3.65, fill=C_SURFACE, border=C_BORDER, accent_bar=C_CYAN)
    add_bullets(
        s2, 0.82, 1.38, 11.70, 3.30,
        "Project Context & End-to-End Scope",
        [
            ("Industry Context", "Modern support desks receive thousands of daily grievances spanning delivery queries, billing disputes, software crashes, fraud, and legal threats."),
            ("Need for Intelligence", "Manual First-In, First-Out (FIFO) ticket reading forces human agents to sift through low-priority praise or routine inquiries while critical incidents wait."),
            ("What We Built", "An automated NLP pipeline pairing Hugging Face RoBERTa with an offline TF-IDF fallback, coupled with an Urgency SLA classifier (High, Medium, Low)."),
            ("Split Dual-Portal Design", "Customers submit complaints and track simple Ticket Numbers (TKT-001) on a clean public portal, while agents monitor prioritized SLA queues updated every 3 seconds."),
            ("Modular 5-Team Engineering", "Separated into independent data/, ml/, nlp/, backend/, frontend/, and tests/ packages synchronized over FastAPI, SQLite, and GitHub CI."),
        ],
        heading_color=C_CYAN,
        heading_size=14.5,
        body_size=11.8,
        space_after=7,
    )

    kpis = [
        ("100.0%", "RoBERTa Val Accuracy", "1.0000 Macro F1 (vs 53.85% TF-IDF)", C_CYAN),
        ("73 Tickets", "Live Production DB", "89.62% Mean Model Confidence", C_TEAL),
        ("3 Seconds", "Live Queue Auto-Sync", "@st.fragment + Cloudflare Tunnel", C_GREEN),
        ("19 / 19", "Pytest Suite Passing", "Unit, DB, API & URL Verified", C_AMBER),
    ]
    for i, (val, lbl, sub, col) in enumerate(kpis):
        add_kpi_tile(s2, 0.60 + i * 3.08, 5.10, 2.88, 1.74, val, lbl, sub, col)

    # =========================================================================
    # SLIDE 3: PROBLEM STATEMENT
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_bg(s3)
    add_header(s3, "Slide 3", "Problem Statement — Key Challenges Addressed", 3, accent=C_RED)

    problems = [
        (
            "1. Unprioritized FIFO Complaint Queues",
            C_RED,
            [
                ("Severity Blindness", "Time-critical incidents (unauthorized transactions, scams, data breaches, legal threats) wait behind routine tracking or positive feedback."),
                ("SLA Breaches & Churn", "No automated urgency score or severity tier (Immediate vs. Same-Day vs. Standard) delays agent response."),
            ],
        ),
        (
            "2. Model Reliability vs. Nuance Trade-off",
            C_AMBER,
            [
                ("Linear Model Underfitting", "Simple keyword or small TF-IDF models score only 53.85% accuracy on unseen sarcastic or nuanced complaints."),
                ("Transformer Offline Risk", "Cloud-only pretrained transformers fail completely if network access drops or Hugging Face weights aren't cached."),
            ],
        ),
        (
            "3. Privacy & Cloud Container Isolation",
            C_CYAN,
            [
                ("Mixed Customer/Agent Views", "Single-page apps expose internal AI confidence scores and other customers' grievance histories to public users."),
                ("Disconnected Deployments", "Customer & Agent apps hosted separately on Streamlit Cloud cannot share isolated container SQLite files."),
            ],
        ),
        (
            "4. Workflow & Cross-Device UI Friction",
            C_PURPLE,
            [
                ("Stale Portals & Sync Delays", "Requiring agents to manually refresh or maintain extra local ports (8501) causes missed submissions."),
                ("Broken Links & Visual Artifacts", "Default React Aria focus outlines created unwanted rectangular boxes around tabs; non-functional tel: links cluttered cards."),
            ],
        ),
    ]
    for idx, (ptitle, pcol, pitems) in enumerate(problems):
        col = idx % 2
        row = idx // 2
        px = 0.60 + col * 6.20
        py = 1.24 + row * 2.86
        add_card(s3, px, py, 5.93, 2.68, fill=C_SURFACE, border=pcol, accent_bar=pcol)
        add_bullets(s3, px + 0.18, py + 0.16, 5.57, 2.38, ptitle, pitems, heading_color=pcol, heading_size=13.5, body_size=11.2, space_after=8)

    # =========================================================================
    # SLIDE 4: OBJECTIVES
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_bg(s4)
    add_header(s4, "Slide 4", "Objectives — Main Goals and Expected Outcomes", 4, accent=C_TEAL)

    goals = [
        ("Objective 1: Clean Text Normalization", "Build deterministic preprocessing (data/preprocess.py) stripping URLs, HTML tags, emails, punctuation & 10k-char edge payloads.", "Clean tokens without word-merging bugs", C_AMBER),
        ("Objective 2: Dual-Engine NLP Classification", "Combine RoBERTa Transformer accuracy with an offline TF-IDF + Balanced Logistic Regression fallback (artifacts/baseline_model.joblib).", "100% validation accuracy + 0-downtime resilience", C_CYAN),
        ("Objective 3: Keyword + Confidence SLA Engine", "Compute urgency_score (0.0–1.0) using 24 High & 24 Medium indicator phrases and map to High / Medium / Low priority buckets.", "Immediate triage of scams, fraud & lawsuits", C_RED),
        ("Objective 4: REST API & Sequential Ticketing", "Serve 6 FastAPI endpoints over SQLite with safe migrations, auto TKT-001 IDs, phone callback storage & workflow status tracking.", "Validated HTTP 200/400/404/422 API layer", C_TEAL),
        ("Objective 5: Split Cloud Portals & Live Sync", "Retire local port 8501; link Customer Cloud Portal to Agent Triage Portal via Cloudflare HTTPS tunnel & 3s @st.fragment auto-sync.", "Instant cross-portal updates & customer privacy", C_GREEN),
        ("Objective 6: Polished Responsive UI & QA", "Fix React Aria borderless tab CSS, remove broken tel: button, verify Desktop/Mobile layouts & pass 19/19 automated tests.", "Presentation-ready multi-device UX", C_PURPLE),
    ]
    for idx, (gtitle, gdesc, gout, gcol) in enumerate(goals):
        col = idx % 2
        row = idx // 2
        gx = 0.60 + col * 6.20
        gy = 1.22 + row * 1.90
        add_card(s4, gx, gy, 5.93, 1.72, fill=C_SURFACE, border=C_BORDER, accent_bar=gcol)
        tb = s4.shapes.add_textbox(Inches(gx + 0.16), Inches(gy + 0.14), Inches(5.61), Inches(1.48))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = gtitle
        p1.font.name = FONT_FAMILY
        p1.font.size = Pt(12.8)
        p1.font.bold = True
        p1.font.color.rgb = gcol
        p1.space_after = Pt(4)
        p2 = tf.add_paragraph()
        p2.text = gdesc
        p2.font.name = FONT_FAMILY
        p2.font.size = Pt(10.6)
        p2.font.color.rgb = C_LIGHT
        p2.space_after = Pt(5)
        p3 = tf.add_paragraph()
        p3.text = f"Expected Outcome -> {gout}"
        p3.font.name = FONT_FAMILY
        p3.font.size = Pt(10.2)
        p3.font.bold = True
        p3.font.color.rgb = C_WHITE

    # =========================================================================
    # SLIDE 5: TECHNOLOGY STACK
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_bg(s5)
    add_header(s5, "Slide 5", "Technology Stack — Languages, Libraries & Cloud Infrastructure", 5, accent=C_PURPLE)

    stack_cards = [
        (
            "Core Language & Deep Learning",
            C_CYAN,
            [
                ("Python 3.11.18", "Primary runtime across ML, FastAPI, Streamlit & pytest."),
                ("Hugging Face Transformers >= 4.40 & PyTorch >= 2.2", "Executes cardiffnlp/twitter-roberta-base-sentiment-latest locally."),
            ],
        ),
        (
            "Classical ML & Data Processing",
            C_AMBER,
            [
                ("Scikit-learn >= 1.4 & Joblib >= 1.3", "TfidfVectorizer + LogisticRegression serialized to .joblib."),
                ("NumPy & Pandas >= 2.2", "Batch CSV ingestion, filtering, grouping & dataframe analytics."),
            ],
        ),
        (
            "Backend API & Validation",
            C_TEAL,
            [
                ("FastAPI >= 0.110 & Uvicorn >= 0.29", "REST server (port 8000) with lifespan model warm-up & CORS."),
                ("Pydantic >= 2.6", "Strict input/output schemas enforcing HTTP 400/422 validation."),
            ],
        ),
        (
            "Database & Persistence",
            C_GREEN,
            [
                ("SQLite3 (backend/complaints.db)", "ACID local relational store with safe ALTER TABLE migrations."),
                ("Sequential TKT-XXX & SLA Fields", "Stores text, sentiment, confidence, urgency, phone & status."),
            ],
        ),
        (
            "Frontend, Charts & Cloud Tunnel",
            C_PURPLE,
            [
                ("Streamlit >= 1.37 & Plotly >= 5.20", "Responsive Customer & Agent portals + 3s @st.fragment live queue."),
                ("Cloudflare Tunnel & GitHub CI", "cloudflared QUIC HTTPS bridge + automated Streamlit Cloud deploys."),
            ],
        ),
        (
            "Testing, Media & Deck Tooling",
            C_RED,
            [
                ("Pytest >= 8.1 & HTTPX >= 0.27", "FastAPI TestClient integration + isolated tmp_path DB tests."),
                ("python-pptx & Pillow (PIL)", "Programmatic slides, editable charts & responsive device frames."),
            ],
        ),
    ]
    for idx, (ctitle, ccol, citems) in enumerate(stack_cards):
        col = idx % 3
        row = idx // 3
        cx = 0.60 + col * 4.10
        cy = 1.24 + row * 2.86
        add_card(s5, cx, cy, 3.92, 2.66, fill=C_SURFACE, border=C_BORDER, accent_bar=ccol)
        add_bullets(s5, cx + 0.16, cy + 0.16, 3.60, 2.38, ctitle, citems, heading_color=ccol, heading_size=13.2, body_size=10.6, space_after=8)

    # =========================================================================
    # SLIDE 6: DATASET DESCRIPTION
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_bg(s6)
    add_header(s6, "Slide 6", "Dataset Description — Sources, Features, Records & Target Variables", 6, accent=C_AMBER)

    add_card(s6, 0.60, 1.22, 6.25, 3.65, fill=C_SURFACE, border=C_BORDER)
    chart_ds = CategoryChartData()
    chart_ds.categories = ["Negative", "Neutral", "Positive"]
    chart_ds.add_series("Curated Benchmark (n=50)", (20, 15, 15))
    chart_ds.add_series("Live DB Records (n=73)", (41, 18, 14))
    cf = s6.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.75), Inches(1.30), Inches(5.95), Inches(3.48), chart_ds
    )
    ch = cf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = "Dataset Records: Curated Benchmark (50) vs. Live SQLite DB (73)"
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(11.5)
    ch.chart_title.text_frame.paragraphs[0].font.color.rgb = C_WHITE
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.font.size = Pt(10)
    ch.legend.font.color.rgb = C_LIGHT
    ch.plots[0].series[0].format.fill.solid()
    ch.plots[0].series[0].format.fill.fore_color.rgb = C_CYAN
    ch.plots[0].series[1].format.fill.solid()
    ch.plots[0].series[1].format.fill.fore_color.rgb = C_TEAL
    ch.category_axis.tick_labels.font.color.rgb = C_LIGHT
    ch.value_axis.tick_labels.font.color.rgb = C_MUTED

    add_card(s6, 0.60, 5.02, 6.25, 1.82, fill=C_CARD, border=C_TEAL)
    add_bullets(
        s6, 0.78, 5.14, 5.90, 1.60,
        "Data Sources & Record Counts",
        [
            ("1. Primary Pretraining Corpus", "TweetEval (~124M tweets) powering cardiffnlp/twitter-roberta-base-sentiment-latest."),
            ("2. Curated Training/Eval Set", "50 balanced complaint scenarios in ml/train.py -> 37 Train / 13 Stratified Validation."),
            ("3. Live SQLite Stream", "73 real submitted complaints logged in backend/complaints.db (44 High, 2 Med, 27 Low)."),
        ],
        heading_color=C_TEAL,
        heading_size=12,
        body_size=10.3,
        space_after=4,
    )

    add_card(s6, 7.05, 1.22, 5.68, 5.62, fill=C_SURFACE, border=C_BORDER, accent_bar=C_AMBER)
    add_bullets(
        s6, 7.25, 1.40, 5.28, 5.25,
        "Input Features, Preprocessing & Target Variables",
        [
            ("Input Features", "raw complaint text, optional Topic category tag, optional callback phone_number, and batch CSV text column."),
            ("Engineered Text Feature", "cleaned_text via data/preprocess.py: lowercased, URLs/HTML/emails stripped, punctuation mapped to spaces, max 10,000 chars."),
            ("Extracted Signal Features", "Word/bigram TF-IDF matrix (2,500 features) + 48 domain urgency indicator terms (24 High, 24 Medium)."),
            ("Target Variable 1 — Sentiment", "3-class label: Negative, Neutral, Positive (plus softmax confidence 0.0–1.0)."),
            ("Target Variable 2 — Urgency SLA", "3-tier operational priority: High (Immediate), Medium (After Urgent), Low (2–3 Days) + urgency_score (0.0–1.0)."),
            ("Target Variable 3 — Ticket State", "Workflow status: Received -> In Review -> Escalated -> Resolved keyed by TKT-001."),
        ],
        heading_color=C_AMBER,
        heading_size=14,
        body_size=10.8,
        space_after=8,
    )

    # =========================================================================
    # SLIDE 7: METHODOLOGY / WORKFLOW
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_bg(s7)
    add_header(s7, "Slide 7", "Methodology / Workflow — End-to-End Implementation Process", 7, accent=C_TEAL)

    steps = [
        ("1. Customer Intake", "Streamlit Cloud UI\nTopic + Text + Phone\nCreates TKT-XXX", C_TEAL),
        ("2. HTTPS Ingress", "Cloudflare Tunnel\ntrycloudflare.com\n-> Port 8000", C_CYAN),
        ("3. Normalization", "clean_text()\nRegex Strip + Space\nPunctuation Map", C_AMBER),
        ("4. Dual NLP Engine", "RoBERTa Primary\nTF-IDF Fallback\nConfidence Score", C_PURPLE),
        ("5. Urgency Triage", "Keyword Boost +\nScore Thresholds\nHigh / Med / Low", C_RED),
        ("6. Agent Auto-Sync", "SQLite + FastAPI\n3s @st.fragment\nStatus -> Tracker", C_GREEN),
    ]
    for idx, (stitle, sdesc, scol) in enumerate(steps):
        sx = 0.60 + idx * 2.05
        add_card(s7, sx, 1.28, 1.88, 2.02, fill=C_CARD, border=scol, accent_bar=scol)
        tb = s7.shapes.add_textbox(Inches(sx + 0.08), Inches(1.42), Inches(1.72), Inches(1.78))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = stitle
        p1.font.name = FONT_FAMILY
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = scol
        p1.space_after = Pt(8)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = sdesc
        p2.font.name = FONT_FAMILY
        p2.font.size = Pt(10.2)
        p2.font.color.rgb = C_LIGHT

        if idx < len(steps) - 1:
            arr = s7.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(sx + 1.90), Inches(2.16), Inches(0.13), Inches(0.24))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_MUTED
            arr.line.fill.background()

    add_card(s7, 0.60, 3.55, 12.13, 3.28, fill=C_SURFACE, border=C_BORDER, accent_bar=C_TEAL)
    add_bullets(
        s7, 0.82, 3.72, 11.70, 3.00,
        "Step-by-Step Build & Cloud Synchronization Workflow",
        [
            ("Phase 1 — Data & Model Foundation", "Implemented clean_text(), trained TF-IDF + LogisticRegression baseline on stratified 75/25 split, and verified RoBERTa local cache inference."),
            ("Phase 2 — FastAPI & SQLite Layer", "Created 6 REST routes (/health, /predict, /predict/batch, /history, /complaints/{ref}, /complaints/{ref}/status) with sequential TKT-XXX generation."),
            ("Phase 3 — Portal Split & Live Tunnel Sync", "Separated Customer Intake (app.py) and Agent Triage Desk (agent_portal.py); retired duplicate port 8501; linked both cloud apps via Cloudflare tunnel + live_backend.json."),
            ("Phase 4 — UI Refinements & Auto-Sync", "Added 3s @st.fragment live queue refresh, kept phone numbers visible while removing broken tel: Call button, and flattened React Aria tab focus styling."),
        ],
        heading_color=C_TEAL,
        heading_size=14,
        body_size=11.0,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 8: ALGORITHM EXPLANATION
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_bg(s8)
    add_header(s8, "Slide 8", "Algorithm Explanation — RoBERTa Transformer, TF-IDF & Urgency SLA", 8, accent=C_CYAN)

    algos = [
        (
            "1. Primary Engine: RoBERTa Transformer",
            C_CYAN,
            [
                ("Backbone Architecture", "cardiffnlp/twitter-roberta-base-sentiment-latest — 12-layer bidirectional Transformer encoder with Multi-Head Self-Attention."),
                ("Contextual Word Embeddings", "Reads entire complaint jointly (up to 512 chars), capturing negation ('not resolved'), sarcasm, and multi-clause grievance tone."),
                ("Classification Head", "Outputs normalized Softmax probabilities across Negative, Neutral, and Positive; highest score sets confidence."),
                ("Offline-First Loading", "Attempts local_files_only=True first in get_transformer_pipeline() to load weights in <1s without internet latency."),
            ],
        ),
        (
            "2. Fallback Engine: TF-IDF + Logistic Regression",
            C_AMBER,
            [
                ("N-Gram Vectorization", "TfidfVectorizer(ngram_range=(1,2), max_features=2500, sublinear_tf=True) weights informative bigrams like 'money back' or 'quick refund'."),
                ("Balanced Linear Classifier", "LogisticRegression(C=1.5, max_iter=1000, class_weight='balanced') compensates for unequal Negative/Neutral/Positive class counts."),
                ("Resilience Role", "Executes automatically if transformer is disabled or unavailable, guaranteeing zero service downtime."),
            ],
        ),
        (
            "3. Domain Urgency Scoring (compute_urgency)",
            C_RED,
            [
                ("Step 1 — Base Severity", "Negative -> confidence; Neutral -> 0.35 * confidence; Positive -> 0.05."),
                ("Step 2 — Keyword Escalation", "+0.35 boost if any of 24 High terms match (fraud, sue, breach, scam, unauthorized, lawyer); +0.15 if 24 Medium terms match (refund, broken, delay)."),
                ("Step 3 — SLA Classification", "Positive without High keyword -> Low; High keyword or score >= 0.70 -> High (Immediate); Medium keyword or >= 0.35 -> Medium; else Low."),
            ],
        ),
    ]
    for idx, (atitle, acol, aitems) in enumerate(algos):
        ax = 0.60 + idx * 4.10
        add_card(s8, ax, 1.24, 3.92, 5.60, fill=C_SURFACE, border=acol, accent_bar=acol)
        add_bullets(s8, ax + 0.16, 1.42, 3.60, 5.25, atitle, aitems, heading_color=acol, heading_size=13.0, body_size=10.6, space_after=8)

    # =========================================================================
    # SLIDE 9: IMPLEMENTATION (CODE SECTIONS + RESPONSIVE UI PREVIEWS)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_bg(s9)
    add_header(s9, "Slide 9", "Implementation — Key Code Modules & Cross-Device UI Output", 9, accent=C_TEAL)

    # Left Column: 4 Key Code Snippet Cards
    code_blocks = [
        (
            "data/preprocess.py — clean_text()",
            C_AMBER,
            "text = URL_PATTERN.sub(' ', HTML_PATTERN.sub(' ', text.lower()))\n"
            "text = text.translate(str.maketrans(punctuation, ' '*len(p)))  # no merge",
            "Purpose: Strips URLs/HTML/emails safely under 10k-char cap while preserving word boundaries.",
        ),
        (
            "nlp/predict.py — Dual NLP & SLA Engine",
            C_CYAN,
            "res = predict_with_transformer(raw, cleaned) or predict_with_baseline(cleaned)\n"
            "urgency, score = compute_urgency(cleaned, sentiment, confidence)  # >=0.70 High",
            "Purpose: Prioritizes RoBERTa contextual inference with instant TF-IDF + keyword urgency triage.",
        ),
        (
            "backend/main.py & database.py — REST + TKT-XXX",
            C_TEAL,
            "@app.post('/predict') -> insert_complaint() -> reference_id='TKT-001'\n"
            "@app.patch('/complaints/{ref}/status') -> update_complaint_status()",
            "Purpose: Validates payloads (400/404/422), logs to SQLite, and serves tracker endpoints.",
        ),
        (
            "frontend/ui_shared.py & agent_portal.py — Sync & CSS",
            C_PURPLE,
            "get_api_base_url(): env -> st.secrets -> localhost:8000 -> live_backend.json\n"
            "@st.fragment(run_every=3)  +  .stTabs [data-testid='stTab'] { box-shadow:none }",
            "Purpose: Bridges Streamlit Cloud to FastAPI via tunnel, auto-syncs every 3s & removes tab boxes.",
        ),
    ]
    for idx, (ctitle, ccol, csnippet, cpurp) in enumerate(code_blocks):
        cy = 1.20 + idx * 1.43
        add_card(s9, 0.60, cy, 6.20, 1.32, fill=C_SURFACE, border=C_BORDER, accent_bar=ccol)
        tb = s9.shapes.add_textbox(Inches(0.76), Inches(cy + 0.10), Inches(5.88), Inches(1.16))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = ctitle
        p1.font.name = FONT_FAMILY
        p1.font.size = Pt(11.2)
        p1.font.bold = True
        p1.font.color.rgb = ccol
        p1.space_after = Pt(2)

        p2 = tf.add_paragraph()
        p2.text = csnippet
        p2.font.name = MONO_FONT
        p2.font.size = Pt(8.6)
        p2.font.color.rgb = C_WHITE
        p2.space_after = Pt(3)

        p3 = tf.add_paragraph()
        p3.text = cpurp
        p3.font.name = FONT_FAMILY
        p3.font.size = Pt(9.6)
        p3.font.color.rgb = C_MUTED

    # Right Column: Responsive Live Output Previews (Desktop 1440x900 + Mobile 390x844)
    add_card(s9, 7.00, 1.20, 5.73, 5.64, fill=C_SURFACE, border=C_CYAN, accent_bar=C_CYAN)
    rtb = s9.shapes.add_textbox(Inches(7.18), Inches(1.32), Inches(5.38), Inches(0.32))
    rp = rtb.text_frame.paragraphs[0]
    rp.text = "Implemented Live UI — Laptop (1440×900) vs. Mobile (390×844)"
    rp.font.name = FONT_FAMILY
    rp.font.size = Pt(12.2)
    rp.font.bold = True
    rp.font.color.rgb = C_CYAN

    # Top right: Desktop/Laptop Mockup
    s9.shapes.add_picture(str(laptop_png), Inches(7.78), Inches(1.66), width=Inches(4.15))

    # Bottom right: Side-by-side Mobile Phone Mockups (Customer + Agent)
    s9.shapes.add_picture(str(phone_cust_png), Inches(7.46), Inches(4.42), height=Inches(2.14))
    s9.shapes.add_picture(str(phone_agent_png), Inches(8.88), Inches(4.42), height=Inches(2.14))

    # Responsive Behavior Callout beside phones
    add_bullets(
        s9, 10.12, 4.46, 2.50, 2.24,
        "Responsive Reflow",
        [
            ("Laptop", "2-col intake + 4-col SLA metrics."),
            ("Phone", "1-col stacked inputs, full-width actions."),
            ("Tabs", "Borderless React Aria + 3s Auto-Sync."),
        ],
        heading_color=C_TEAL,
        heading_size=11,
        body_size=9.5,
        space_after=4,
    )

    cap_m = s9.shapes.add_textbox(Inches(7.36), Inches(6.57), Inches(2.65), Inches(0.22))
    cmp = cap_m.text_frame.paragraphs[0]
    cmp.alignment = PP_ALIGN.CENTER
    cmp.text = "Customer (390px)   |   Agent (390px)"
    cmp.font.name = FONT_FAMILY
    cmp.font.size = Pt(8.8)
    cmp.font.bold = True
    cmp.font.color.rgb = C_LIGHT

    # =========================================================================
    # SLIDE 10: RESULTS AND EVALUATION
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_bg(s10)
    add_header(s10, "Slide 10", "Results and Evaluation — Metrics, Testing & Live Verification", 10, accent=C_GREEN)

    add_card(s10, 0.60, 1.22, 5.85, 3.60, fill=C_SURFACE, border=C_BORDER)
    eval_chart = CategoryChartData()
    eval_chart.categories = ["Accuracy (%)", "Macro F1 (%)", "Weighted F1 (%)", "Neg F1 (%)", "Pos F1 (%)"]
    eval_chart.add_series("Baseline TF-IDF + LogReg", (53.85, 51.62, 53.25, 72.73, 25.00))
    eval_chart.add_series("RoBERTa Transformer", (100.00, 100.00, 100.00, 100.00, 100.00))
    ecf = s10.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.74), Inches(1.30), Inches(5.57), Inches(3.42), eval_chart
    )
    ec = ecf.chart
    ec.has_title = True
    ec.chart_title.text_frame.text = "Validation Benchmark (n=13 Stratified Held-Out Split)"
    ec.chart_title.text_frame.paragraphs[0].font.size = Pt(11.5)
    ec.chart_title.text_frame.paragraphs[0].font.color.rgb = C_WHITE
    ec.has_legend = True
    ec.legend.position = XL_LEGEND_POSITION.BOTTOM
    ec.legend.font.size = Pt(10)
    ec.legend.font.color.rgb = C_LIGHT
    ec.plots[0].series[0].format.fill.solid()
    ec.plots[0].series[0].format.fill.fore_color.rgb = C_AMBER
    ec.plots[0].series[1].format.fill.solid()
    ec.plots[0].series[1].format.fill.fore_color.rgb = C_GREEN
    ec.category_axis.tick_labels.font.color.rgb = C_LIGHT
    ec.category_axis.tick_labels.font.size = Pt(9.5)
    ec.value_axis.tick_labels.font.color.rgb = C_MUTED
    ec.value_axis.maximum_scale = 110.0

    add_card(s10, 0.60, 4.98, 5.85, 1.86, fill=C_CARD, border=C_CYAN)
    add_bullets(
        s10, 0.78, 5.10, 5.49, 1.65,
        "How We Tested End-to-End (Observed Outputs)",
        [
            ("Pytest Offline Regression", "Ran HF_HUB_OFFLINE=1 pytest -v tests/test_api.py -> 19 / 19 PASSED in 41.22s."),
            ("Live Cloud Tunnel & DB", "Tunnel /health -> 200 OK; 73 SQLite tickets logged at 89.62% average confidence."),
            ("RoBERTa Confidence", "90.54% mean validation probability with 1.0000 F1 across Neg, Neu, and Pos classes."),
        ],
        heading_color=C_CYAN,
        heading_size=12.2,
        body_size=10.3,
        space_after=4,
    )

    add_card(s10, 6.65, 1.22, 6.08, 5.62, fill=C_SURFACE, border=C_GREEN, accent_bar=C_GREEN)
    th_tb = s10.shapes.add_textbox(Inches(6.85), Inches(1.38), Inches(5.68), Inches(0.38))
    th_p = th_tb.text_frame.paragraphs[0]
    th_p.text = "Automated Test Matrix (tests/test_api.py — 19 / 19 Passed)"
    th_p.font.name = FONT_FAMILY
    th_p.font.size = Pt(13.2)
    th_p.font.bold = True
    th_p.font.color.rgb = C_GREEN

    table_shape = s10.shapes.add_table(6, 3, Inches(6.85), Inches(1.84), Inches(5.68), Inches(4.78))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(1.65)
    tbl.columns[1].width = Inches(3.15)
    tbl.columns[2].width = Inches(0.88)

    rows_data = [
        ("Test Module", "Test Method & Verification Scope", "Result"),
        ("1. TestPreprocess\n(4 Unit Tests)", "Normal cleaning, HTML/URL/email stripping, None/int/empty guards & 10k truncation.", "4 / 4\nPASSED"),
        ("2. TestModelInference\n(4 Unit Tests)", "High-urgency keyword trigger (fraud/sue), Positive low-urgency safeguard & negative scoring.", "4 / 4\nPASSED"),
        ("3. TestDatabase\n(2 DB Tests)", "Isolated temp_db SQLite transactions, TKT-XXX refs, batch insert & analytics rollup.", "2 / 2\nPASSED"),
        ("4. TestAPIEndpoints\n(8 HTTP Tests)", "TestClient /health, /predict, 400/422 errors, /predict/batch, /history filter, ticket status PATCH & 404.", "8 / 8\nPASSED"),
        ("5. URL Resolution\n(1 Config Test)", "get_api_base_url() env/secrets precedence, live_backend.json fallback & portal imports.", "1 / 1\nPASSED"),
    ]
    for r_i, row_vals in enumerate(rows_data):
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_CARD if r_i == 0 else (RGBColor(21, 32, 54) if r_i % 2 == 1 else C_SURFACE)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (r_i == 0 or c_i == 2) else PP_ALIGN.LEFT
            p.text = val
            p.font.name = FONT_FAMILY
            p.font.size = Pt(10.5 if r_i == 0 else 9.9)
            p.font.bold = (r_i == 0 or c_i in (0, 2))
            p.font.color.rgb = C_CYAN if r_i == 0 else (C_GREEN if c_i == 2 else C_LIGHT)

    # =========================================================================
    # SLIDE 11: APPLICATIONS AND LIMITATIONS
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_bg(s11)
    add_header(s11, "Slide 11", "Applications and Limitations — Real-World Use & Constraints", 11, accent=C_AMBER)

    add_card(s11, 0.60, 1.24, 5.95, 5.60, fill=C_SURFACE, border=C_TEAL, accent_bar=C_TEAL)
    add_bullets(
        s11, 0.80, 1.44, 5.55, 5.20,
        "Real-World Applications",
        [
            ("E-Commerce & Logistics Support", "Prioritizes shattered, missing, or stolen package grievances above delivery ETA questions and runs batch CSV audits."),
            ("Banking & FinTech Fraud Triage", "Instantly catches 'unauthorized charge', 'scam', 'chargeback', and 'hacked' keywords into Immediate (High) SLA."),
            ("SaaS & Cloud Operations Desks", "Routes 'system down', 'crash', and 'security breach' outage alerts ahead of billing receipt or onboarding requests."),
            ("Travel, Aviation & Customer Care", "Captures callback phone numbers on urgent cancellation complaints while offering public TKT-XXX status lookup."),
        ],
        heading_color=C_TEAL,
        heading_size=14.5,
        body_size=11.4,
        space_after=10,
    )

    add_card(s11, 6.78, 1.24, 5.95, 5.60, fill=C_SURFACE, border=C_RED, accent_bar=C_RED)
    add_bullets(
        s11, 6.98, 1.44, 5.55, 5.20,
        "Current Project Limitations",
        [
            ("Small Baseline Training Corpus", "Baseline TF-IDF trains on 50 curated samples (53.85% val accuracy), making RoBERTa essential for nuanced phrasing."),
            ("Local Backend & Tunnel Uptime", "Cloudflare Quick Tunnel (trycloudflare.com) relies on the host PC staying online and changes URL upon tunnel restart."),
            ("English-Centric NLP Backbone", "twitter-roberta-base targets English complaints; mixed Hindi/Hinglish text may lower confidence without translation."),
            ("SQLite Concurrency & Manual Dialing", "Single-file SQLite limits heavy concurrent writes; tel: callback button was removed so agents dial displayed numbers manually."),
        ],
        heading_color=C_RED,
        heading_size=14.5,
        body_size=11.4,
        space_after=10,
    )

    # =========================================================================
    # SLIDE 12: CONCLUSION AND FUTURE SCOPE
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_bg(s12)
    add_header(s12, "Slide 12", "Conclusion and Future Scope — Summary & Roadmap", 12, accent=C_PURPLE)

    add_card(s12, 0.60, 1.24, 5.95, 5.60, fill=C_SURFACE, border=C_GREEN, accent_bar=C_GREEN)
    add_bullets(
        s12, 0.80, 1.44, 5.55, 5.20,
        "Conclusion — What Was Achieved",
        [
            ("Complete Modular Architecture", "Built decoupled data/, ml/, nlp/, backend/, frontend/, and tests/ layers synced on GitHub main."),
            ("Verified High Accuracy & Resilience", "RoBERTa achieved 100.0% validation accuracy (1.0000 Macro F1) alongside automatic TF-IDF offline fallback."),
            ("Live Split Cloud Portal Architecture", "Connected deployed Customer & Agent portals via Cloudflare HTTPS tunnel, TKT-XXX tracking, and 3s @st.fragment auto-sync."),
            ("Polished UX & Full Test Coverage", "Delivered clean borderless React Aria tabs, responsive Desktop/Mobile UIs, and 19 / 19 passing pytest checks."),
        ],
        heading_color=C_GREEN,
        heading_size=14.5,
        body_size=11.4,
        space_after=10,
    )

    add_card(s12, 6.78, 1.24, 5.95, 5.60, fill=C_SURFACE, border=C_PURPLE, accent_bar=C_PURPLE)
    add_bullets(
        s12, 6.98, 1.44, 5.55, 5.20,
        "Future Scope — Next-Generation Upgrades",
        [
            ("Managed Cloud DB & Hosted API", "Migrate SQLite + local tunnel to managed PostgreSQL (Supabase/Neon) and deploy FastAPI on Cloud Run / Render for 24/7 persistence."),
            ("WebRTC In-Browser Calling", "Integrate Twilio Voice or Plivo SDKs to allow verified one-click outbound callbacks directly from the Agent Desk."),
            ("Multilingual XLM-RoBERTa Support", "Upgrade inference to multilingual Transformers to analyze Hindi, Hinglish, and regional language feedback natively."),
            ("Agent RBAC & Automated Alerts", "Add team authentication, ticket assignment workflows, Slack/SMS SLA breach alerts & active learning from resolved cases."),
        ],
        heading_color=C_PURPLE,
        heading_size=14.5,
        body_size=11.4,
        space_after=10,
    )

    prs.save(OUT_PPTX)
    return OUT_PPTX


if __name__ == "__main__":
    out = build_deck()
    print(f"Generated 12-slide presentation at: {out}")
