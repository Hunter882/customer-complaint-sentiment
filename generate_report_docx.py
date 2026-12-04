"""Generate a formatted Academic Project Report (.docx) matching the mandatory report structure."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent
OUT_DOCX = PROJECT_ROOT / "Customer_Complaint_Sentiment_Project_Report.docx"

ASSETS_DIR = Path(
    r"C:\Users\adity\.gemini\antigravity\brain\d45cb1bc-e529-453d-9777-37b240a56e56\scratch\pptx_assets"
)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

LAPTOP_MOCKUP = ASSETS_DIR / "laptop_customer_desktop.png"
PHONE_CUST_MOCKUP = ASSETS_DIR / "phone_customer_mobile.png"
PHONE_AGENT_MOCKUP = ASSETS_DIR / "phone_agent_mobile.png"

NAVY = RGBColor(15, 34, 68)
BLUE = RGBColor(14, 116, 144)
DARK = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load Segoe UI or fallback bitmap font cleanly."""
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def create_report_diagrams() -> tuple[Path, Path]:
    """Generate high-DPI Architecture Flow Diagram and Validation Comparison Chart PNGs."""
    arch_path = ASSETS_DIR / "report_architecture_flow.png"
    chart_path = ASSETS_DIR / "report_eval_benchmark.png"

    # 1. Architecture Flowchart (1400x460)
    aw, ah = 1400, 460
    img = Image.new("RGB", (aw, ah), (248, 250, 252))
    d = ImageDraw.Draw(img)
    f_title = _load_font(26, bold=True)
    f_box_t = _load_font(20, bold=True)
    f_box_s = _load_font(15, bold=False)

    d.text((36, 20), "End-to-End Split Cloud & Hugging Face ZeroGPU Pipeline", fill=(15, 34, 68), font=f_title)

    nodes = [
        ("1. Customer Portal", "Streamlit Cloud UI\nTopic + Text + Phone\nCreates TKT-XXX", (13, 148, 136)),
        ("2. HTTPS Gateway", "live_backend.json\n/gradio_api Proxy\nCORS + Pydantic", (2, 132, 199)),
        ("3. Preprocess", "clean_text()\nURL/HTML/Email\n10k Cap + Spaces", (217, 119, 6)),
        ("4. Dual NLP Engine", "RoBERTa Primary\nTF-IDF Fallback\nConfidence 0.0-1.0", (124, 58, 237)),
        ("5. SLA Urgency", "Keyword Boost +\nThreshold >=0.70/0.35\nHigh / Med / Low", (220, 38, 38)),
        ("6. Agent Triage", "SQLite Persistence\n3s @st.fragment\nStatus -> Tracker", (22, 163, 74)),
    ]
    bw, bh = 195, 290
    gap = 32
    start_x = 34
    top_y = 95
    for idx, (ntitle, ndesc, ncol) in enumerate(nodes):
        bx = start_x + idx * (bw + gap)
        d.rounded_rectangle([bx, top_y, bx + bw, top_y + bh], radius=16, fill=(255, 255, 255), outline=ncol, width=3)
        d.rounded_rectangle([bx, top_y, bx + bw, top_y + 48], radius=16, fill=ncol)
        d.rectangle([bx, top_y + 30, bx + bw, top_y + 48], fill=ncol)
        d.text((bx + 12, top_y + 12), ntitle, fill=(255, 255, 255), font=f_box_t)
        d.multiline_text((bx + 14, top_y + 72), ndesc, fill=(30, 41, 59), font=f_box_s, spacing=10)
        if idx < len(nodes) - 1:
            ax1 = bx + bw + 4
            ax2 = bx + bw + gap - 4
            ay = top_y + bh // 2
            d.line([(ax1, ay), (ax2 - 8, ay)], fill=(71, 85, 105), width=4)
            d.polygon([(ax2, ay), (ax2 - 12, ay - 8), (ax2 - 12, ay + 8)], fill=(71, 85, 105))

    d.text(
        (36, 412),
        "Bidirectional Sync: Agent updates status (Received -> In Review -> Escalated -> Resolved); Customer queries TKT-XXX live.",
        fill=(71, 85, 105),
        font=f_box_s,
    )
    img.save(arch_path)

    # 2. Validation Comparison Bar Chart (1280x560)
    cw, ch = 1280, 560
    cimg = Image.new("RGB", (cw, ch), (248, 250, 252))
    cd = ImageDraw.Draw(cimg)
    cd.text((40, 22), "Model Validation Performance Comparison (n = 13 Stratified Validation Split)", fill=(15, 34, 68), font=f_title)

    # Legend
    cd.rectangle([42, 68, 64, 86], fill=(245, 158, 11))
    cd.text((74, 66), "Baseline TF-IDF + Logistic Regression", fill=(30, 41, 59), font=f_box_s)
    cd.rectangle([410, 68, 432, 86], fill=(22, 163, 74))
    cd.text((442, 66), "Primary RoBERTa Transformer (cardiffnlp)", fill=(30, 41, 59), font=f_box_s)

    metrics = [
        ("Accuracy", 53.85, 100.00),
        ("Macro F1", 51.62, 100.00),
        ("Weighted F1", 53.25, 100.00),
        ("Negative F1", 72.73, 100.00),
        ("Neutral F1", 57.14, 100.00),
        ("Positive F1", 25.00, 100.00),
    ]
    plot_l, plot_r, plot_t, plot_b = 90, 1220, 120, 470
    cd.line([(plot_l, plot_t), (plot_l, plot_b), (plot_r, plot_b)], fill=(100, 116, 139), width=2)

    for pct in (0, 25, 50, 75, 100):
        yy = int(plot_b - (pct / 100.0) * (plot_b - plot_t))
        cd.line([(plot_l, yy), (plot_r, yy)], fill=(226, 232, 240), width=1)
        cd.text((34, yy - 10), f"{pct}%", fill=(100, 116, 139), font=f_box_s)

    group_w = (plot_r - plot_l) // len(metrics)
    bar_w = 52
    for idx, (label, base_v, rob_v) in enumerate(metrics):
        gx = plot_l + idx * group_w + 32
        bh1 = int((base_v / 100.0) * (plot_b - plot_t))
        bh2 = int((rob_v / 100.0) * (plot_b - plot_t))
        cd.rectangle([gx, plot_b - bh1, gx + bar_w, plot_b], fill=(245, 158, 11))
        cd.text((gx + 4, plot_b - bh1 - 22), f"{base_v:.1f}%", fill=(180, 83, 9), font=f_box_s)
        cd.rectangle([gx + bar_w + 10, plot_b - bh2, gx + 2 * bar_w + 10, plot_b], fill=(22, 163, 74))
        cd.text((gx + bar_w + 12, plot_b - bh2 - 22), f"{rob_v:.1f}%", fill=(21, 128, 61), font=f_box_s)
        cd.text((gx + 10, plot_b + 14), label, fill=(15, 34, 68), font=f_box_t)

    cimg.save(chart_path)
    return arch_path, chart_path


def _shade_cell(cell, hex_color: str) -> None:
    """Apply solid shading to a Word table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tc_pr.append(shd)


def _add_page_number_footer(section) -> None:
    """Configure running header and footer with PAGE field."""
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("Customer Complaint Sentiment Detection & Real-Time Triage System")
    hr.font.name = "Calibri"
    hr.font.size = Pt(9)
    hr.font.color.rgb = MUTED

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr1 = fp.add_run("Project Report  |  Page ")
    fr1.font.name = "Calibri"
    fr1.font.size = Pt(9.5)
    fr1.font.color.rgb = MUTED

    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), "PAGE")
    fp._p.append(fld_simple)


def _add_heading(doc: Document, text: str, level: int = 1) -> None:
    """Add styled chapter/section heading."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "Calibri"
        run.font.bold = True
        run.font.color.rgb = NAVY if level == 1 else BLUE
        if level == 1:
            run.font.size = Pt(18)
        elif level == 2:
            run.font.size = Pt(13.5)
    h.paragraph_format.space_before = Pt(12 if level == 1 else 9)
    h.paragraph_format.space_after = Pt(6 if level == 1 else 4)


def _add_body(doc: Document, text: str, *, bold_prefix: str | None = None, space_after: int = 6) -> None:
    """Add justified body paragraph with optional bold lead-in."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Calibri"
        r0.font.size = Pt(11)
        r0.font.color.rgb = DARK
    r1 = p.add_run(text)
    r1.font.name = "Calibri"
    r1.font.size = Pt(11)
    r1.font.color.rgb = DARK


def _add_bullets(doc: Document, items: Iterable[tuple[str, str]]) -> None:
    """Add bullet list with bold titles."""
    for lead, body in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(4)
        if lead:
            r0 = p.add_run(f"{lead}: ")
            r0.bold = True
            r0.font.name = "Calibri"
            r0.font.size = Pt(10.8)
            r0.font.color.rgb = NAVY
        r1 = p.add_run(body)
        r1.font.name = "Calibri"
        r1.font.size = Pt(10.8)
        r1.font.color.rgb = DARK


def _add_styled_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    """Render a clean styled table with navy header row and alternating row shading."""
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for c_idx, htext in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        _shade_cell(cell, "0F2244")
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(3)
        r = p.add_run(htext)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row_vals in enumerate(rows, start=1):
        bg_hex = "F1F5F9" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_idx].cells[c_idx]
            _shade_cell(cell, bg_hex)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.space_before = Pt(2.5)
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(9.8)
            r.bold = c_idx == 0
            r.font.color.rgb = DARK

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def _add_code_block(doc: Document, caption: str, code_text: str) -> None:
    """Render a shaded monospace code snippet box inside a single-cell table."""
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(5)
    cap.paragraph_format.space_after = Pt(2)
    cr = cap.add_run(caption)
    cr.bold = True
    cr.font.name = "Calibri"
    cr.font.size = Pt(10)
    cr.font.color.rgb = BLUE

    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = "Table Grid"
    cell = tbl.rows[0].cells[0]
    _shade_cell(cell, "0F172A")
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(226, 232, 240)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(3)


def build_report() -> Path:
    """Assemble the complete academic project report and write OUT_DOCX."""
    arch_png, eval_png = create_report_diagrams()

    doc = Document()
    section = doc.sections[0]
    section.different_first_page_header_footer = True
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.95)
    section.right_margin = Inches(0.95)
    _add_page_number_footer(section)

    # =========================================================================
    # TITLE PAGE
    # =========================================================================
    tp_top = doc.add_paragraph()
    tp_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp_top.paragraph_format.space_before = Pt(24)
    r_inst = tp_top.add_run("PROJECT REPORT\n")
    r_inst.bold = True
    r_inst.font.name = "Calibri"
    r_inst.font.size = Pt(14)
    r_inst.font.color.rgb = BLUE

    tp_title = doc.add_paragraph()
    tp_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp_title.paragraph_format.space_before = Pt(18)
    tp_title.paragraph_format.space_after = Pt(10)
    rt = tp_title.add_run("CUSTOMER COMPLAINT SENTIMENT DETECTION\n& REAL-TIME AGENT TRIAGE SYSTEM")
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.color.rgb = NAVY

    tp_sub = doc.add_paragraph()
    tp_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp_sub.paragraph_format.space_after = Pt(24)
    rs = tp_sub.add_run(
        "Dual-Engine NLP Inference (RoBERTa Transformer + TF-IDF Fallback), Urgency SLA Escalation,\n"
        "FastAPI + SQLite Persistence, and Split Streamlit Cloud Portals Hosted on Hugging Face Spaces"
    )
    rs.italic = True
    rs.font.name = "Calibri"
    rs.font.size = Pt(12)
    rs.font.color.rgb = MUTED

    _add_styled_table(
        doc,
        ["Role & Module Ownership", "Student Name", "University Roll Number"],
        [
            ["Student 1 — NLP & Urgency Scoring (nlp/)", "ADITYA", ""],
            ["Student 2 — Data Preprocessing (data/)", "[STUDENT NAME 2]", ""],
            ["Student 3 — Baseline ML Training (ml/)", "[STUDENT NAME 3]", ""],
            ["Student 4 — Backend API & Database (backend/)", "[STUDENT NAME 4]", ""],
            ["Student 5 — Frontend Split Portals (frontend/)", "[STUDENT NAME 5]", ""],
        ],
    )

    tp_sup = doc.add_paragraph()
    tp_sup.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp_sup.paragraph_format.space_before = Pt(18)
    tp_sup.paragraph_format.line_spacing = 1.35
    r_sup_lbl = tp_sup.add_run("Under the Supervision of\n")
    r_sup_lbl.font.name = "Calibri"
    r_sup_lbl.font.size = Pt(11.5)
    r_sup_lbl.font.color.rgb = MUTED
    r_sup_name = tp_sup.add_run("[SUPERVISOR NAME]\n")
    r_sup_name.bold = True
    r_sup_name.font.name = "Calibri"
    r_sup_name.font.size = Pt(13)
    r_sup_name.font.color.rgb = NAVY
    r_sup_desg = tp_sup.add_run("Assistant Professor, Department of [Computer Science & Engineering]\n[College / University Name]\n")
    r_sup_desg.font.name = "Calibri"
    r_sup_desg.font.size = Pt(11.5)
    r_sup_desg.font.color.rgb = DARK

    tp_links = doc.add_paragraph()
    tp_links.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp_links.paragraph_format.space_before = Pt(20)
    rl = tp_links.add_run(
        "Repository: https://github.com/Hunter882/customer-complaint-sentiment\n"
        "Customer Portal: https://customer-sentiment-detection-system.streamlit.app/\n"
        "Agent Portal: https://customer-sentiment-detection-system-agent.streamlit.app/\n"
        "Cloud API Space: https://shadowmonarck097-mynewwebsite.hf.space/gradio_api"
    )
    rl.font.name = "Calibri"
    rl.font.size = Pt(9.8)
    rl.font.color.rgb = BLUE

    doc.add_page_break()

    # =========================================================================
    # ABSTRACT
    # =========================================================================
    _add_heading(doc, "Abstract", level=1)
    _add_body(
        doc,
        "Modern customer support operations handle high volumes of unstructured textual feedback across "
        "web forms, billing desks, and logistics channels. Traditional First-In, First-Out (FIFO) ticketing "
        "queues treat critical incidents—such as unauthorized account charges, fraud, data breaches, and "
        "legal threats—with the same priority as routine inquiries or positive praise. Delaying escalation "
        "on severe grievances creates compliance risk, customer churn, and SLA violations.",
    )
    _add_body(
        doc,
        "This project presents a complete, modular Customer Complaint Sentiment Detection and Real-Time Agent "
        "Triage System engineered across six cleanly decoupled Python packages (data/, ml/, nlp/, backend/, "
        "frontend/, and tests/). Incoming customer feedback undergoes defensive regex text normalization "
        "(clean_text), followed by a resilient dual-model NLP pipeline: primary inference using the pretrained "
        "Hugging Face Transformer cardiffnlp/twitter-roberta-base-sentiment-latest, backed by an automatic "
        "TF-IDF (1–2 n-grams) + Balanced Logistic Regression fallback serialized via joblib. A domain-specific "
        "urgency escalation engine combines prediction confidence with 48 curated severity indicator phrases "
        "(24 High, 24 Medium) to classify complaints into Immediate (High), Same-Day (Medium), and Standard (Low) "
        "SLA tiers.",
    )
    _add_body(
        doc,
        "To protect privacy while supporting real-time collaboration, the user interface is split into two "
        "independent Streamlit Community Cloud portals connected continuously to a permanent Hugging Face Spaces "
        "(ZeroGPU + FastAPI) backend and SQLite database. Customers submit issues with optional callback phone "
        "numbers, receive simple sequential Ticket Numbers (e.g., TKT-001), and track workflow progress without "
        "exposing internal AI metrics. Support agents monitor a live priority queue auto-syncing every 3 seconds "
        "via @st.fragment(run_every=3). On a stratified held-out benchmark (n = 13), the RoBERTa Transformer achieved "
        "100.0% accuracy and 1.0000 Macro F1 (90.54% mean confidence) versus 53.85% accuracy for the small-corpus "
        "TF-IDF baseline. Automated pytest verification passes 19 / 19 tests in 26.85s, and 74 live complaints are "
        "actively persisted on the deployed cloud backend with 89.39% mean confidence.",
    )

    _add_styled_table(
        doc,
        ["Key Performance Indicator", "Measured Value", "Verification Basis"],
        [
            ["Primary Model Accuracy / Macro F1", "100.00% / 1.0000", "Held-out stratified validation split (n = 13)"],
            ["Baseline TF-IDF Accuracy / Macro F1", "53.85% / 0.5162", "Trained on 37 samples, validated on 13 samples"],
            ["Live Cloud Complaints Logged", "74 Tickets (89.39% Mean Conf.)", "Hugging Face Spaces SQLite DB (TKT-001 to TKT-074)"],
            ["Automated Test Suite (pytest)", "19 / 19 Passed (26.85s)", "Offline regression across preprocess, NLP, DB & API"],
            ["Cross-Portal Sync Latency", "3 Seconds Auto-Refresh", "@st.fragment(run_every=3) + HF ZeroGPU FastAPI"],
        ],
    )

    doc.add_page_break()

    # =========================================================================
    # TABLE OF CONTENTS
    # =========================================================================
    _add_heading(doc, "Table of Contents", level=1)
    _add_styled_table(
        doc,
        ["Section", "Title & Scope"],
        [
            ["Title Page", "Project Identity, Group Roster, Department & Supervisor Details"],
            ["Abstract", "Executive Project Summary & Key Verified Performance Metrics"],
            ["Chapter 1", "Introduction — Domain Context, Scope & 5-Person Modular Layout"],
            ["Chapter 2", "Problem Statement and Objectives — Challenges Solved & Expected Outcomes"],
            ["Chapter 3", "Dataset Description — Pretraining, Curated Benchmark, Live Stream & Features"],
            ["Chapter 4", "Tools and Technologies Used — NLP, ML, FastAPI, SQLite, Streamlit & Hosting"],
            ["Chapter 5", "Proposed Methodology — End-to-End Cloud Pipeline & Iterative Refinements"],
            ["Chapter 6", "Model Implementation — Preprocessing, Dual NLP, SLA Scoring, API & UI Code"],
            ["Chapter 7", "Results and Performance Evaluation — Metrics, Charts, Pytest & Live Checks"],
            ["Chapter 8", "System Interface and Output — Desktop/Laptop vs. Mobile Phone Views"],
            ["Chapter 9", "Conclusion and Future Scope — Summary, Limitations & Production Roadmap"],
            ["References", "Academic Papers, Framework Documentation & Live Repository Links"],
        ],
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    _add_heading(doc, "Chapter 1: Introduction", level=1)

    _add_heading(doc, "1.1 Background and Motivation", level=2)
    _add_body(
        doc,
        "Customer retention in digital commerce, financial services, and SaaS platforms depends heavily "
        "on how quickly support organizations identify and resolve high-severity failures. When complaints arrive "
        "solely in chronological order, severe grievances—such as an unauthorized debit, security breach, or "
        "defective delivery requiring immediate callback—become buried beneath benign delivery questions or "
        "compliments. Automated sentiment analysis paired with domain urgency escalation allows support desks "
        "to reorganize incoming tickets dynamically by Service Level Agreement (SLA) risk rather than submission timestamp.",
    )

    _add_heading(doc, "1.2 System Overview and Scope", level=2)
    _add_body(
        doc,
        "The Customer Complaint Sentiment Detection & Real-Time Agent Triage System provides an end-to-end "
        "web platform spanning ingestion, NLP inference, SQLite persistence, and multi-portal triage. Customers "
        "interact through a lightweight public Streamlit Cloud portal where they choose a complaint category, "
        "optionally provide an urgent callback phone number, receive an immediate Ticket Number (TKT-001 format), "
        "and track live status transitions (Received -> In Review -> Escalated -> Resolved). Internally, support "
        "agents operate a dedicated Triage & Analytics Portal featuring auto-refreshing SLA buckets, bulk CSV "
        "batch scoring, interactive Plotly analytics, and historical filtering.",
    )

    _add_heading(doc, "1.3 Modular 5-Person Engineering Architecture", level=2)
    _add_body(
        doc,
        "The repository (github.com/Hunter882/customer-complaint-sentiment) enforces clean module boundaries "
        "so five team members can develop, test, and maintain components concurrently without merge conflicts:",
    )
    _add_styled_table(
        doc,
        ["Team Member", "Module Path", "Core Responsibilities & Deliverables"],
        [
            ["Member 1 (ADITYA)", "nlp/predict.py", "RoBERTa Transformer pipeline, baseline fallback loader, compute_urgency() scoring rules"],
            ["Member 2", "data/preprocess.py", "clean_text() normalization, regex URL/HTML/email removal, punctuation spacing & 10k cap"],
            ["Member 3", "ml/train.py", "TF-IDF + LogisticRegression training on SAMPLE_DATA, F1 evaluation & baseline_model.joblib"],
            ["Member 4", "backend/database.py, main.py", "SQLite3 schema, TKT-XXX generator, safe migrations, 6 FastAPI endpoints & Pydantic validation"],
            ["Member 5", "frontend/*.py", "Split Customer & Agent Streamlit Cloud apps, React Aria CSS styling & API/tunnel discovery"],
            ["Shared QA", "tests/test_api.py", "19 unit, DB, TestClient HTTP validation & frontend URL resolution tests"],
        ],
    )

    # =========================================================================
    # CHAPTER 2: PROBLEM STATEMENT AND OBJECTIVES
    # =========================================================================
    _add_heading(doc, "Chapter 2: Problem Statement and Objectives", level=1)

    _add_heading(doc, "2.1 Problem Statement", level=2)
    _add_body(
        doc,
        "Customer care teams face four interconnected operational and architectural bottlenecks when relying on "
        "conventional ticket inboxes or monolithic single-file demo dashboards:",
    )
    _add_bullets(
        doc,
        [
            ("Queue Blindness & Delayed SLA Response", "First-In, First-Out queues fail to distinguish urgent legal/fraud complaints from routine queries, delaying escalation on critical failures."),
            ("Model Reliability vs. Accuracy Trade-Off", "Linear baselines trained on small sample sets underfit sarcasm and nuanced wording (53.85% accuracy), whereas cloud-only transformer APIs fail completely when offline."),
            ("Privacy Exposure & Container Isolation", "Single-page dashboards mix customer submission with internal confidence scores and cross-user records; splitting two Streamlit apps across separate cloud containers broke data sharing due to isolated local SQLite files."),
            ("Presentation & Cross-Device UI Friction", "Manual refreshes caused missed tickets, duplicate local server ports (8501) caused confusion, non-functional tel: call buttons cluttered cards, and Streamlit's React Aria tab focus outlines left unwanted rectangular boxes."),
        ],
    )

    _add_heading(doc, "2.2 Project Objectives and Expected Outcomes", level=2)
    _add_styled_table(
        doc,
        ["Objective", "Technical Implementation", "Verified Outcome"],
        [
            ["1. Defensive Text Normalization", "Regex stripping of URLs/HTML/emails + punctuation-to-space mapping + 10k cap in preprocess.py", "Clean tokens without adjacent-word merging (4/4 unit tests pass)"],
            ["2. Dual-Engine NLP Classification", "RoBERTa primary inference with local_files_only cache priority + TF-IDF joblib fallback", "100.0% RoBERTa validation accuracy + zero offline downtime"],
            ["3. Hybrid Urgency SLA Prioritization", "Confidence weighting + 24 High / 24 Medium keyword triggers in compute_urgency()", "Accurate separation into Immediate, Same-Day & Standard queues"],
            ["4. Unified API & Simple Ticketing", "6 FastAPI routes over SQLite generating sequential TKT-001 IDs + 4 workflow statuses", "Validated HTTP 200/400/404/422 API layer"],
            ["5. Continuous 24/7 Cloud Sync", "Deployed FastAPI + Gradio ZeroGPU Space on Hugging Face + 3s @st.fragment auto-refresh", "Both Streamlit Cloud portals stay live even when laptop is off"],
            ["6. Responsive Shadow-Free UI", "Borderless React Aria [data-testid='stTab'] CSS, removed broken call button, Desktop/Mobile reflow", "Clean Desktop (1440x900) & Mobile (390x844) experience"],
        ],
    )

    # =========================================================================
    # CHAPTER 3: DATASET DESCRIPTION
    # =========================================================================
    _add_heading(doc, "Chapter 3: Dataset Description", level=1)

    _add_heading(doc, "3.1 Multi-Source Data Design", level=2)
    _add_body(
        doc,
        "The system integrates three complementary data layers across pretraining, baseline calibration, and live operations:",
    )
    _add_bullets(
        doc,
        [
            ("Pretrained Transformer Representation (TweetEval / Twitter-RoBERTa)", "Primary NLP inference leverages cardiffnlp/twitter-roberta-base-sentiment-latest, pretrained on approximately 124M tweets and fine-tuned on TweetEval 3-class sentiment labels (Negative, Neutral, Positive)."),
            ("Curated Complaint Benchmark (ml/train.py -> SAMPLE_DATA)", "A labeled benchmark corpus of 50 realistic customer service messages distributed across 20 Negative complaints (40%, covering fraud, double debits, outages, defective items, lawsuits), 15 Neutral inquiries (30%, covering tracking numbers, hours, VAT invoices, SAML SSO), and 15 Positive reviews (30%). Split 75/25 stratified (random_state=42) into 37 training and 13 held-out validation samples."),
            ("Live Production Stream (backend/complaints.db)", "Every live portal submission is persisted to SQLite. As of final verification on Hugging Face Spaces, 74 complaints (TKT-001 through TKT-074) are logged: 42 Negative (56.76%), 18 Neutral (24.32%), and 14 Positive (18.92%), with Urgency SLA distribution of 45 High (60.81%), 2 Medium (2.70%), and 27 Low (36.49%) at an 89.39% mean prediction confidence."),
        ],
    )

    _add_heading(doc, "3.2 Features, Preprocessing Pipeline, and Target Variables", level=2)
    _add_styled_table(
        doc,
        ["Schema Category", "Field / Variable", "Data Type & Role"],
        [
            ["Input Features", "text, topic tag, phone_number", "Raw grievance string (capped at 10,000 chars), category prefix, optional callback string"],
            ["Normalized Feature", "cleaned_text (clean_text)", "Lowercased text with http/www URLs, HTML <tags>, emails & punctuation replaced by spaces"],
            ["ML Features", "TF-IDF Vectorizer (1–2 n-grams)", "2,500 max sublinear TF-IDF features + 48 domain urgency indicator keywords"],
            ["Target 1 — Sentiment", "sentiment & confidence", "3 classes: Negative | Neutral | Positive; continuous probability confidence [0.0, 1.0]"],
            ["Target 2 — Urgency", "urgency & urgency_score", "3 SLA levels: High | Medium | Low; computed priority score [0.0, 1.0]"],
            ["Target 3 — Workflow", "reference_id & status", "Sequential TKT-XXX identifier; workflow states: Received, In Review, Escalated, Resolved"],
        ],
    )

    # =========================================================================
    # CHAPTER 4: TOOLS AND TECHNOLOGIES USED
    # =========================================================================
    _add_heading(doc, "Chapter 4: Tools and Technologies Used", level=1)
    _add_body(
        doc,
        "All software dependencies are pinned cleanly in requirements.txt (full stack) and requirements-backend.txt "
        "(lean container runtime) using Python 3.11.18 inside an isolated virtual environment:",
    )
    _add_styled_table(
        doc,
        ["Layer", "Technology / Library", "Purpose in System"],
        [
            ["Runtime", "Python 3.11.18", "Core language executing NLP, API, database & UI modules"],
            ["Deep Learning & NLP", "transformers >= 4.40, torch >= 2.2", "Executes cardiffnlp/twitter-roberta-base-sentiment-latest locally"],
            ["Classical ML", "scikit-learn >= 1.4, joblib >= 1.3", "TF-IDF + Balanced LogisticRegression training & baseline_model.joblib"],
            ["Data Handling", "pandas >= 2.2, numpy >= 1.26", "Batch CSV ingestion, table filtering & Plotly aggregations"],
            ["Backend Framework", "fastapi >= 0.110, uvicorn >= 0.29, pydantic >= 2.6", "Serves 6 REST endpoints, Swagger /docs & HTTP 400/404/422 validation"],
            ["Database", "SQLite3 (complaints.db)", "Zero-setup transactional storage with safe ALTER TABLE schema migrations"],
            ["Frontend & Charts", "streamlit >= 1.37, plotly >= 5.20", "Split Customer & Agent portals, @st.fragment(run_every=3) live queue, Donut/Box charts"],
            ["Cloud Hosting", "Hugging Face Spaces (Gradio ZeroGPU) + Streamlit Cloud + GitHub", "24/7 permanent API URL (/gradio_api) + continuous Git-triggered UI deployments"],
            ["Local Backup Tooling", "Cloudflare Tunnel (cloudflared) + PowerShell Watchdog", "One-click Start_Always_On.bat fallback with sleep prevention & auto-sync"],
            ["Testing & Reporting", "pytest >= 8.1, httpx >= 0.27, python-pptx, Pillow, python-docx", "19 automated tests + slide deck & formatted Word report generation"],
        ],
    )

    # =========================================================================
    # CHAPTER 5: PROPOSED METHODOLOGY
    # =========================================================================
    _add_heading(doc, "Chapter 5: Proposed Methodology", level=1)

    _add_heading(doc, "5.1 End-to-End Architecture and Execution Flow", level=2)
    _add_body(
        doc,
        "The system processes each grievance through a deterministic six-stage pipeline linking public customer "
        "ingestion directly to internal agent SLA triage (Figure 1):",
    )

    fig1 = doc.add_paragraph()
    fig1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fig1.add_run().add_picture(str(arch_png), width=Inches(6.35))
    cap1 = doc.add_paragraph()
    cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap1.paragraph_format.space_after = Pt(8)
    rc1 = cap1.add_run("Figure 1: Six-Stage Cloud Architecture connecting Split Streamlit Cloud Portals to Hugging Face FastAPI.")
    rc1.italic = True
    rc1.font.size = Pt(9.5)
    rc1.font.color.rgb = MUTED

    _add_heading(doc, "5.2 Split Portal & Persistent Cloud Bridge Methodology", level=2)
    _add_body(
        doc,
        "Initially, local testing revealed that separate Streamlit Cloud deployments defaulted to 127.0.0.1:8000 "
        "and wrote to isolated container databases. To establish true continuous synchronization even when a "
        "developer laptop is powered off, we engineered three coordinated mechanisms:",
    )
    _add_bullets(
        doc,
        [
            ("Dynamic API Resolution Waterfall (get_api_base_url)", "Resolves backend base URL dynamically via: (1) API_BASE_URL environment variable, (2) Streamlit Cloud st.secrets, (3) local 127.0.0.1:8000 health check, and (4) shared frontend/live_backend.json configuration."),
            ("Hugging Face ZeroGPU + FastAPI Route Proxy", "Deploying FastAPI inside Hugging Face Spaces (SHADOWMONARCK097/MyNewWebSite) revealed that Gradio's ZeroGPU reverse proxy routes SvelteKit pages at / while forwarding /gradio_api/* directly to uvicorn. Launching demo.launch(prevent_thread_lock=True) and prepending FastAPI routes under /gradio_api/* exposed /health, /predict, /predict/batch, /history, and /complaints/{ref} cleanly at https://shadowmonarck097-mynewwebsite.hf.space/gradio_api."),
            ("3-Second Fragment Auto-Sync", "The Agent Portal wraps its Live Triage Queue inside @st.fragment(run_every=3) with an interactive Auto-Sync (3s) toggle, refreshing incoming customer tickets every 3 seconds without full-page flicker."),
        ],
    )

    _add_heading(doc, "5.3 Iterative Engineering and UX Refinements", level=2)
    _add_bullets(
        doc,
        [
            ("Retired Duplicate Local Port 8501", "Decommissioned the redundant local Customer Portal so all public submissions flow exclusively through the single deployed Customer Portal."),
            ("Simple Ticket Numbering & Privacy Masking", "Added sequential TKT-001 identifiers and a dedicated Track Your Request tab showing workflow progress (Received, In Review, Escalated, Resolved) without exposing internal AI sentiment or confidence scores."),
            ("Phone Number Visibility & UI Hygiene", "Retained optional customer phone number display on agent triage cards for urgent callbacks while removing non-functional tel: links per operator feedback."),
            ("React Aria Tab Styling Fix", "Browser DOM inspection showed Streamlit 1.67 renders tabs via React Aria ([role='tablist'], [data-testid='stTab'], .react-aria-SelectionIndicator) rather than legacy data-baseweb selectors. Adding React Aria focus/hover/selected CSS overrides stripped all gray rectangular backgrounds and focus outlines while retaining crisp cyan (#38bdf8) active underlines across both portals."),
        ],
    )

    # =========================================================================
    # CHAPTER 6: MODEL IMPLEMENTATION
    # =========================================================================
    _add_heading(doc, "Chapter 6: Model Implementation", level=1)

    _add_heading(doc, "6.1 Text Preprocessing (data/preprocess.py)", level=2)
    _add_body(
        doc,
        "The clean_text() function normalizes arbitrary inputs defensively before classification, translating "
        "punctuation to spaces rather than empty strings so adjacent words never concatenate:",
    )
    _add_code_block(
        doc,
        "Listing 1: Defensive Text Normalization in data/preprocess.py",
        """
if len(text) > max_len:
    text = text[:max_len]  # MAX_TEXT_LENGTH = 10000
text = URL_PATTERN.sub(" ", text.lower())
text = HTML_PATTERN.sub(" ", text)
text = EMAIL_PATTERN.sub(" ", text)
text = text.translate(str.maketrans(string.punctuation, " " * len(string.punctuation)))
return MULTISPACE_PATTERN.sub(" ", text).strip()
        """,
    )

    _add_heading(doc, "6.2 Baseline Training & Dual-Model Inference (ml/train.py, nlp/predict.py)", level=2)
    _add_body(
        doc,
        "The baseline Scikit-learn pipeline constructs a TF-IDF vectorizer (ngram_range=(1, 2), max_features=2500, "
        "sublinear_tf=True) paired with LogisticRegression(C=1.5, max_iter=1000, class_weight='balanced', "
        "random_state=42) serialized to artifacts/baseline_model.joblib. At runtime, predict_sentiment() loads "
        "the Hugging Face RoBERTa pipeline using local_files_only=True first for speed, falling back cleanly "
        "to the baseline model or rule_based_fallback for empty text:",
    )
    _add_code_block(
        doc,
        "Listing 2: Hybrid Urgency SLA Escalation Logic in nlp/predict.py",
        """
base_score = confidence if sentiment == "Negative" else (0.35 * confidence if sentiment == "Neutral" else 0.05)
keyword_boost = (0.35 if has_high_keyword else 0.0) + (0.15 if has_med_keyword else 0.0)
urgency_score = min(1.0, base_score + keyword_boost)

if sentiment == "Positive" and not has_high_keyword:
    urgency_level = "Low"
elif has_high_keyword or urgency_score >= 0.70:
    urgency_level = "High"
elif has_med_keyword or urgency_score >= 0.35:
    urgency_level = "Medium"
else:
    urgency_level = "Low"
        """,
    )

    _add_heading(doc, "6.3 FastAPI Endpoints & SQLite Layer (backend/main.py, database.py)", level=2)
    _add_body(
        doc,
        "The backend exposes six documented REST routes: GET /health, POST /predict (returning reference_id='TKT-XXX' "
        "and status='Received'), POST /predict/batch, GET /history (with sentiment/urgency filters and analytics "
        "rollups), GET /complaints/{reference_id}, and PATCH /complaints/{reference_id}/status (validating "
        "VALID_STATUSES = ('Received', 'In Review', 'Escalated', 'Resolved')). Safe ALTER TABLE migrations in "
        "init_db() upgrade legacy schemas without data loss, while FastAPI enforces HTTP 400 on whitespace text, "
        "404 on unknown ticket lookups, and 422 on malformed JSON payloads.",
    )

    _add_heading(doc, "6.4 Frontend Portal Sync & Styling (frontend/ui_shared.py, agent_portal.py)", level=2)
    _add_code_block(
        doc,
        "Listing 3: React Aria Borderless Tab CSS & Auto-Sync Fragment (frontend/)",
        """
.stTabs [data-testid="stTab"], .stTabs [role="tab"],
.stTabs [role="tab"][data-focused="true"], .stTabs [role="tab"][data-focus-visible="true"] {
    background: transparent !important; box-shadow: none !important; outline: none !important;
}
.stTabs .react-aria-SelectionIndicator { background-color: #38bdf8 !important; }

@st.fragment(run_every=3)
def _render_triage_queue_live() -> None:
    _render_triage_queue_body()
        """,
    )

    # =========================================================================
    # CHAPTER 7: RESULTS AND PERFORMANCE EVALUATION
    # =========================================================================
    _add_heading(doc, "Chapter 7: Results and Performance Evaluation", level=1)

    _add_heading(doc, "7.1 Model Benchmark: Baseline TF-IDF vs. RoBERTa Transformer", level=2)
    _add_body(
        doc,
        "Both models were evaluated on the exact same 13-sample stratified held-out validation split derived "
        "from SAMPLE_DATA (5 Negative, 4 Neutral, 4 Positive). While the TF-IDF baseline achieves 53.85% "
        "overall accuracy due to limited linear training examples (n = 37), the primary RoBERTa Transformer "
        "achieves 100.00% accuracy and 1.0000 Macro F1 with 90.54% mean prediction confidence (Table 1 & Figure 2).",
    )

    _add_styled_table(
        doc,
        ["Class / Aggregate Metric", "TF-IDF Baseline (P / R / F1)", "RoBERTa Transformer (P / R / F1)", "Support"],
        [
            ["Negative Complaints", "0.6667 / 0.8000 / 0.7273", "1.0000 / 1.0000 / 1.0000", "5"],
            ["Neutral Inquiries", "0.6667 / 0.5000 / 0.5714", "1.0000 / 1.0000 / 1.0000", "4"],
            ["Positive Feedback", "0.2500 / 0.2500 / 0.2500", "1.0000 / 1.0000 / 1.0000", "4"],
            ["Overall Accuracy", "53.85% (0.5385)", "100.00% (1.0000)", "13"],
            ["Macro Avg F1 / Weighted F1", "0.5162 / 0.5325", "1.0000 / 1.0000", "13"],
            ["Mean Validation Confidence", "—", "90.54% (0.9054)", "13"],
        ],
    )

    fig2 = doc.add_paragraph()
    fig2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fig2.add_run().add_picture(str(eval_png), width=Inches(5.95))
    cap2 = doc.add_paragraph()
    cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap2.paragraph_format.space_after = Pt(8)
    rc2 = cap2.add_run("Figure 2: Side-by-Side Classification Benchmark — TF-IDF Baseline vs. RoBERTa Transformer.")
    rc2.italic = True
    rc2.font.size = Pt(9.5)
    rc2.font.color.rgb = MUTED

    _add_heading(doc, "7.2 Testing Methodology and Automated Pytest Results", level=2)
    _add_body(
        doc,
        "End-to-end verification was executed offline using HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1 via "
        "pytest -v tests/test_api.py, completing 19 / 19 tests in 26.85 seconds alongside live cloud HTTP "
        "health/ticket probes:",
    )
    _add_styled_table(
        doc,
        ["Test Suite", "Tests Executed", "Verification Assertions & Methodology", "Outcome"],
        [
            ["TestPreprocess", "4 Unit Tests", "Normal cleaning, HTML/URL/email stripping, None/empty/int guards, 10k truncation", "4 / 4 PASSED"],
            ["TestModelInference", "4 Unit Tests", "High-urgency keyword boost (fraud/sue), Positive low-urgency safeguard & negative tone", "4 / 4 PASSED"],
            ["TestDatabase", "2 DB Tests", "Isolated SQLite tmp_path inserts, batch logging, TKT-XXX format & analytics rollup", "2 / 2 PASSED"],
            ["TestAPIEndpoints", "8 HTTP Tests", "TestClient /health (200), /predict, 400/422 errors, /predict/batch, /history, PATCH status, 404", "8 / 8 PASSED"],
            ["URL Resolution", "1 Config Test", "get_api_base_url() env/secrets precedence, live_backend.json lookup & portal imports", "1 / 1 PASSED"],
        ],
    )

    _add_heading(doc, "7.3 Live Cloud Deployment & Production Database Telemetry", level=2)
    _add_body(
        doc,
        "Live probing of https://shadowmonarck097-mynewwebsite.hf.space/gradio_api confirmed HTTP 200 OK on "
        "/gradio_api/health (status: 'healthy', database: 'connected', model: 'ready') and active persistence "
        "across 74 customer tickets (42 Negative, 18 Neutral, 14 Positive; 45 High, 2 Medium, 27 Low SLA; "
        "89.39% mean confidence), including verified ticket TKT-074 updated to 'In Review' from the Agent Portal.",
    )

    # =========================================================================
    # CHAPTER 8: SYSTEM INTERFACE AND OUTPUT
    # =========================================================================
    _add_heading(doc, "Chapter 8: System Interface and Output", level=1)

    _add_heading(doc, "8.1 Customer Portal and Agent Triage Portal Walkthrough", level=2)
    _add_bullets(
        doc,
        [
            ("Customer Support & Feedback Portal (customer-sentiment-detection-system.streamlit.app)", "Displays an emerald-teal header with live connectivity badge ('Support Desk Online'), clean flat tabs ('Submit a Complaint' and 'Track Your Request'), topic selector, optional phone callback box, instant TKT-XXX banner, and 3-step visual progress tracker."),
            ("Support Agent Triage Portal (customer-sentiment-detection-system-agent.streamlit.app)", "Displays 4 SLA KPI cards (Immediate High, After Urgent Medium, Standard Low, Negative Share), 3s Auto-Sync toggle, priority radio filters, inline workflow status updaters, Quick Test sandbox, Batch CSV uploader with downloadable annotated CSV, and interactive Plotly Sentiment-vs-Urgency analytics."),
        ],
    )

    _add_heading(doc, "8.2 Cross-Device Responsive Comparison (Desktop / Laptop vs. Mobile Phone)", level=2)
    _add_body(
        doc,
        "Both portals were visually verified in Chromium across wide Desktop/Laptop viewports (1440 x 900) "
        "and Mobile Phone viewports (390 x 844). On Laptop/Desktop screens, the layout expands up to 1,180 px "
        "rendering side-by-side form and guidance columns plus 4-column SLA metric rows. On Mobile screens, "
        "Streamlit columns collapse smoothly into a clean single-column stack with full-width buttons, "
        "readable contrast cards, and horizontally scrollable tabs (Figures 3 and 4).",
    )

    if LAPTOP_MOCKUP.exists():
        fig3 = doc.add_paragraph()
        fig3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fig3.add_run().add_picture(str(LAPTOP_MOCKUP), width=Inches(5.15))
        cap3 = doc.add_paragraph()
        cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap3.paragraph_format.space_after = Pt(6)
        rc3 = cap3.add_run("Figure 3: Deployed Customer Support & Feedback Portal on Laptop / Desktop (1440 x 900 Viewport).")
        rc3.italic = True
        rc3.font.size = Pt(9.5)
        rc3.font.color.rgb = MUTED

    if PHONE_CUST_MOCKUP.exists() and PHONE_AGENT_MOCKUP.exists():
        ptbl = doc.add_table(rows=1, cols=2)
        ptbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for idx, (ppath, cap_txt) in enumerate([
            (PHONE_CUST_MOCKUP, "Customer Portal (Mobile 390 x 844)"),
            (PHONE_AGENT_MOCKUP, "Agent Triage Portal (Mobile 390 x 844)"),
        ]):
            cell = ptbl.rows[0].cells[idx]
            cp = cell.paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.add_run().add_picture(str(ppath), height=Inches(3.25))
            lp = cell.add_paragraph()
            lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            lr = lp.add_run(cap_txt)
            lr.bold = True
            lr.font.size = Pt(9.5)
            lr.font.color.rgb = NAVY

        cap4 = doc.add_paragraph()
        cap4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap4.paragraph_format.space_before = Pt(4)
        cap4.paragraph_format.space_after = Pt(6)
        rc4 = cap4.add_run("Figure 4: Responsive Mobile Smartphone Views (390 x 844) of Customer and Agent Portals.")
        rc4.italic = True
        rc4.font.size = Pt(9.5)
        rc4.font.color.rgb = MUTED

    # =========================================================================
    # CHAPTER 9: CONCLUSION AND FUTURE SCOPE
    # =========================================================================
    _add_heading(doc, "Chapter 9: Conclusion and Future Scope", level=1)

    _add_heading(doc, "9.1 Conclusion and Limitations", level=2)
    _add_body(
        doc,
        "The Customer Complaint Sentiment Detection & Real-Time Agent Triage System successfully demonstrates "
        "an end-to-end, cloud-synchronized AI support platform built with clean 5-person modularity. Combining "
        "the RoBERTa Transformer (100.0% validation accuracy) with an offline TF-IDF fallback and deterministic "
        "urgency escalation resolves FIFO queue blindness while keeping public intake decoupled from internal SLA "
        "analytics. Hosting FastAPI permanently on Hugging Face Spaces ZeroGPU alongside two Streamlit Community "
        "Cloud portals eliminated local tunnel dependency, verified across 19 / 19 passing tests and 74 persisted complaints.",
    )
    _add_body(
        doc,
        "Current system constraints include: (1) baseline calibration relies on a 50-sample curated corpus "
        "(making RoBERTa essential for generalized complaints); (2) SQLite limits high-concurrency multi-worker "
        "writes compared to client-server relational engines; (3) the primary Transformer targets English-language "
        "text rather than Hinglish or regional dialects; and (4) Hugging Face's free Space sleeps after 48 hours "
        "of complete inactivity while agent phone callbacks are dialed manually after tel: link removal.",
    )

    _add_heading(doc, "9.2 Future Scope", level=2)
    _add_bullets(
        doc,
        [
            ("Managed Cloud PostgreSQL Migration", "Replace container-local SQLite with Supabase or Neon PostgreSQL to guarantee durable multi-replica storage across backend restarts."),
            ("Programmable WebRTC / Twilio Voice Callbacks", "Integrate browser-embedded voice SDKs so agents can initiate logged outbound callbacks directly from high-urgency tickets."),
            ("Multilingual Complaint Support (XLM-RoBERTa)", "Adopt multilingual transformer checkpoints to classify Hindi, Hinglish, and regional grievances natively without accuracy loss."),
            ("Role-Based Access Control & Automated SLA Alerts", "Add OAuth/RBAC agent authentication, ticket assignment tracking, Slack/email crisis webhooks, and active retraining on resolved tickets."),
        ],
    )

    # =========================================================================
    # REFERENCES
    # =========================================================================
    _add_heading(doc, "References", level=1)
    refs = [
        "[1] Barbieri, F., Camacho-Collados, J., Espinosa-Anke, L., & Neves, L. (2020). TweetEval: Unified Benchmark and Comparative Evaluation for Tweet Classification (cardiffnlp/twitter-roberta-base-sentiment-latest). Findings of EMNLP.",
        "[2] Liu, Y., Ott, M., Goyal, N., et al. (2019). RoBERTa: A Robustly Optimized BERT Pretraining Approach. arXiv preprint arXiv:1907.11692.",
        "[3] Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine Learning in Python (TfidfVectorizer & LogisticRegression). Journal of Machine Learning Research, 12, 2825–2830.",
        "[4] Wolf, T., Debut, L., Sanh, V., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. EMNLP System Demonstrations.",
        "[5] Ramírez, S. (2018–2026). FastAPI & Pydantic Documentation: Asynchronous Python Web APIs. https://fastapi.tiangolo.com/",
        "[6] Streamlit Inc. (2024–2026). Streamlit Documentation, Community Cloud & @st.fragment Architecture. https://docs.streamlit.io/",
        "[7] Hugging Face Inc. (2024–2026). Hugging Face Spaces & ZeroGPU Gradio Integration. https://huggingface.co/docs/hub/spaces",
        "[8] Plotly Technologies Inc. & SQLite Consortium. Interactive Analytics & Embedded Relational Storage. https://plotly.com/python/ | https://sqlite.org/",
        "[9] Pytest & Encode HTTPX Teams. Automated Python & FastAPI Integration Testing. https://docs.pytest.org/",
        "[10] Project Repository & Deployed Services. GitHub: https://github.com/Hunter882/customer-complaint-sentiment | Hosted API: https://shadowmonarck097-mynewwebsite.hf.space/gradio_api",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.32)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(ref)
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
        r.font.color.rgb = DARK

    doc.save(OUT_DOCX)
    return OUT_DOCX


if __name__ == "__main__":
    out = build_report()
    print(f"Generated Word Project Report at: {out}")
