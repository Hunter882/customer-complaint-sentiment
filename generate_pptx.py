"""Generate a 13-slide executive PowerPoint deck for the Customer Complaint Sentiment Detection System."""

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

# Color Palette (Modern Executive Dark Slate + Cyan/Teal/Coral/Emerald Accents)
C_BG = RGBColor(11, 17, 32)         # #0b1120
C_SURFACE = RGBColor(19, 28, 49)    # #131c31
C_CARD = RGBColor(26, 37, 60)       # #1a253c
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
C_DARK_TEXT = RGBColor(11, 17, 32)

FONT_FAMILY = "Segoe UI"


def _round_paste(canvas: Image.Image, src: Image.Image, box: tuple[int, int, int, int], radius: int) -> None:
    """Resize src to box (x, y, w, h) and composite cleanly with rounded corners."""
    x, y, w, h = box
    resized = src.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    canvas.paste(resized, (x, y), mask)


def create_device_mockups() -> tuple[Path, Path, Path]:
    """Wrap raw desktop and mobile screenshots in crisp laptop and smartphone device frames."""
    laptop_out = MOCKUP_DIR / "laptop_customer_desktop.png"
    phone_cust_out = MOCKUP_DIR / "phone_customer_mobile.png"
    phone_agent_out = MOCKUP_DIR / "phone_agent_mobile.png"

    # 1. Laptop Mockup for Desktop 1440x900 screenshot
    scr_desktop = Image.open(RAW_CUSTOMER_DESKTOP)
    lw, lh = 1560, 1020
    laptop = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(laptop)
    # Screen lid
    draw.rounded_rectangle([85, 16, lw - 85, lh - 96], radius=34, fill=(30, 41, 59, 255), outline=(71, 85, 105, 255), width=4)
    # Camera dot
    draw.ellipse([lw // 2 - 7, 29, lw // 2 + 7, 43], fill=(56, 189, 248, 220))
    # Screen content
    _round_paste(laptop, scr_desktop, (115, 56, lw - 230, lh - 180), radius=14)
    # Metallic lower deck + notch
    draw.rounded_rectangle([14, lh - 96, lw - 14, lh - 46], radius=16, fill=(71, 85, 105, 255), outline=(100, 116, 139, 255), width=2)
    draw.rounded_rectangle([lw // 2 - 110, lh - 96, lw // 2 + 110, lh - 78], radius=8, fill=(51, 65, 85, 255))
    laptop.save(laptop_out)

    # 2 & 3. Smartphone Mockups for 390x844 mobile screenshots
    def build_phone(src_path: Path, dst_path: Path, border_accent: tuple[int, int, int, int]) -> None:
        scr = Image.open(src_path)
        pw, ph = 460, 960
        phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(phone)
        d.rounded_rectangle([8, 8, pw - 8, ph - 8], radius=58, fill=(24, 33, 52, 255), outline=border_accent, width=5)
        # Screen starts below the top Dynamic Island bezel so toolbar icons remain 100% clear
        _round_paste(phone, scr, (28, 62, pw - 56, ph - 94), radius=34)
        # Dynamic island pill centered cleanly in top bezel
        d.rounded_rectangle([pw // 2 - 56, 26, pw // 2 + 56, 46], radius=10, fill=(11, 17, 32, 255))
        phone.save(dst_path)

    build_phone(RAW_CUSTOMER_MOBILE, phone_cust_out, (45, 212, 191, 220))
    build_phone(RAW_AGENT_MOBILE, phone_agent_out, (56, 189, 248, 220))

    return laptop_out, phone_cust_out, phone_agent_out


def add_bg(slide) -> None:
    """Fill slide with deep slate background and subtle top/bottom accent bars."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_BG
    bg.line.fill.background()

    # Subtle decorative top bar
    top_strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.06))
    top_strip.fill.solid()
    top_strip.fill.fore_color.rgb = C_CYAN
    top_strip.line.fill.background()


def add_header(slide, badge: str, title: str, slide_num: int, total: int = 13, accent: RGBColor = C_CYAN) -> None:
    """Add uniform chapter pill, bold slide title, divider rule, and footer."""
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(0.28), Inches(2.25), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = C_CARD
    pill.line.color.rgb = accent
    pill.line.width = Pt(1.2)
    ptf = pill.text_frame
    ptf.margin_left = Inches(0.08)
    ptf.margin_right = Inches(0.08)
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

    tbox = slide.shapes.add_textbox(Inches(2.98), Inches(0.20), Inches(9.2), Inches(0.62))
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

    # Footer
    fbox = slide.shapes.add_textbox(Inches(0.6), Inches(7.10), Inches(8.5), Inches(0.28))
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
    """Create a styled rounded rectangle card with optional top accent stripe."""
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
    body_size: int = 11.5,
    space_after: int = 6,
) -> None:
    """Render a card title plus bold-lead bullet points inside a padded textbox."""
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
    """Create a prominent stat KPI card."""
    add_card(slide, x, y, w, h, fill=C_CARD, border=accent, accent_bar=accent)
    tb = slide.shapes.add_textbox(Inches(x + 0.12), Inches(y + 0.16), Inches(w - 0.24), Inches(h - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True

    p_val = tf.paragraphs[0]
    p_val.alignment = PP_ALIGN.CENTER
    p_val.text = value
    p_val.font.name = FONT_FAMILY
    p_val.font.size = Pt(24)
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
    """Construct all 13 presentation slides and save to OUT_PPTX."""
    laptop_png, phone_cust_png, phone_agent_png = create_device_mockups()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE PAGE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_bg(s1)

    # Decorative Hero Container
    add_card(s1, 0.75, 0.95, 11.83, 4.35, fill=C_SURFACE, border=C_CYAN, accent_bar=C_TEAL)

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.25), Inches(1.38), Inches(3.85), Inches(0.38))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_CARD
    badge.line.color.rgb = C_TEAL
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "AI-POWERED CUSTOMER EXPERIENCE PLATFORM"
    bp.font.name = FONT_FAMILY
    bp.font.size = Pt(10.5)
    bp.font.bold = True
    bp.font.color.rgb = C_TEAL

    tb1 = s1.shapes.add_textbox(Inches(1.25), Inches(1.92), Inches(10.8), Inches(1.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p_t = tf1.paragraphs[0]
    p_t.text = "Customer Complaint Sentiment Detection\n& Real-Time Triage System"
    p_t.font.name = FONT_FAMILY
    p_t.font.size = Pt(36)
    p_t.font.bold = True
    p_t.font.color.rgb = C_WHITE

    p_sub = tf1.add_paragraph()
    p_sub.text = (
        "Dual-Engine NLP Inference (RoBERTa + TF-IDF)  •  Urgency SLA Escalation  •  "
        "FastAPI + SQLite  •  Split Streamlit Cloud Portals"
    )
    p_sub.font.name = FONT_FAMILY
    p_sub.font.size = Pt(15)
    p_sub.font.color.rgb = C_CYAN
    p_sub.space_before = Pt(14)

    # Tech Highlight Pills along bottom of hero
    pills = [
        ("NLP Engine", "cardiffnlp/twitter-roberta-base", C_CYAN),
        ("Backend API", "FastAPI + SQLite (6 Endpoints)", C_TEAL),
        ("Live Bridge", "Cloudflare Tunnel + 3s Auto-Sync", C_GREEN),
        ("Quality Gate", "19 / 19 Pytest Verified", C_AMBER),
    ]
    for idx, (k, v, col) in enumerate(pills):
        px = 1.25 + idx * 2.75
        add_card(s1, px, 4.10, 2.55, 0.88, fill=C_CARD, border=col)
        pb = s1.shapes.add_textbox(Inches(px + 0.12), Inches(4.18), Inches(2.31), Inches(0.74))
        ptf = pb.text_frame
        ptf.word_wrap = True
        pk = ptf.paragraphs[0]
        pk.text = k.upper()
        pk.font.name = FONT_FAMILY
        pk.font.size = Pt(9.5)
        pk.font.bold = True
        pk.font.color.rgb = col
        pv = ptf.add_paragraph()
        pv.text = v
        pv.font.name = FONT_FAMILY
        pv.font.size = Pt(11.5)
        pv.font.bold = True
        pv.font.color.rgb = C_WHITE
        pv.space_before = Pt(3)

    # Bottom Metadata Strip
    add_card(s1, 0.75, 5.55, 11.83, 1.25, fill=C_CARD, border=C_BORDER)
    mb = s1.shapes.add_textbox(Inches(1.15), Inches(5.70), Inches(11.0), Inches(0.95))
    mtf = mb.text_frame
    mtf.word_wrap = True
    mp1 = mtf.paragraphs[0]
    mp1.text = "Deployed Customer Portal:  customer-sentiment-detection-system.streamlit.app   |   Deployed Agent Portal:  customer-sentiment-detection-system-agent.streamlit.app"
    mp1.font.name = FONT_FAMILY
    mp1.font.size = Pt(11.5)
    mp1.font.bold = True
    mp1.font.color.rgb = C_LIGHT
    mp2 = mtf.add_paragraph()
    mp2.text = "Repository: github.com/Hunter882/customer-complaint-sentiment (Branch: main)   •   5-Module Engineering Architecture (data, ml, nlp, backend, frontend, tests)"
    mp2.font.name = FONT_FAMILY
    mp2.font.size = Pt(11)
    mp2.font.color.rgb = C_MUTED
    mp2.space_before = Pt(8)

    # =========================================================================
    # SLIDE 2: ABSTRACT
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_bg(s2)
    add_header(s2, "Abstract", "Executive Overview & System Summary", 2, accent=C_TEAL)

    add_card(s2, 0.60, 1.22, 12.13, 3.65, fill=C_SURFACE, border=C_BORDER, accent_bar=C_TEAL)
    abs_tb = s2.shapes.add_textbox(Inches(0.85), Inches(1.42), Inches(11.63), Inches(3.25))
    atf = abs_tb.text_frame
    atf.word_wrap = True

    ap1 = atf.paragraphs[0]
    ap1.text = (
        "Customer support teams frequently handle high volumes of unstructured feedback where severe operational "
        "incidents—such as account fraud, unauthorized billing, safety hazards, and legal threats—are buried inside "
        "standard First-In, First-Out (FIFO) queues. Delaying responses on urgent cases risks customer churn, "
        "regulatory penalties, and reputational harm."
    )
    ap1.font.name = FONT_FAMILY
    ap1.font.size = Pt(13.5)
    ap1.font.color.rgb = C_LIGHT
    ap1.space_after = Pt(12)

    ap2 = atf.add_paragraph()
    ap2.text = (
        "This project delivers a modular, production-ready Customer Complaint Sentiment Detection & Triage System "
        "spanning six decoupled layers: text normalization (data/), baseline ML training (ml/), dual-engine NLP & "
        "urgency escalation (nlp/), FastAPI + SQLite persistence (backend/), split Customer & Agent portals (frontend/), "
        "and automated pytest validation (tests/)."
    )
    ap2.font.name = FONT_FAMILY
    ap2.font.size = Pt(13.5)
    ap2.font.color.rgb = C_LIGHT
    ap2.space_after = Pt(12)

    ap3 = atf.add_paragraph()
    ap3.text = (
        "Key engineering contributions include combining Hugging Face RoBERTa with an offline TF-IDF fallback, computing "
        "actionable High/Medium/Low SLA tiers, splitting public Customer intake (TKT-XXX generation + callback phone + "
        "privacy-safe tracking) from the Agent Triage Desk (3-second @st.fragment auto-sync), bridging Streamlit Cloud "
        "to the local SQLite database over a Cloudflare HTTPS tunnel, and refining responsive React Aria UI styling."
    )
    ap3.font.name = FONT_FAMILY
    ap3.font.size = Pt(13.5)
    ap3.font.color.rgb = C_WHITE

    kpis = [
        ("100%", "Transformer Accuracy", "1.0000 Macro F1 vs 53.85% TF-IDF", C_CYAN),
        ("73 Tickets", "Live DB Complaints Logged", "89.62% Mean Prediction Confidence", C_TEAL),
        ("3 Seconds", "Live Queue Auto-Sync", "@st.fragment + Cloudflare Tunnel", C_GREEN),
        ("19 / 19", "Pytest Suite Passing", "Offline Verified in 41.22s", C_AMBER),
    ]
    for i, (val, lbl, sub, col) in enumerate(kpis):
        add_kpi_tile(s2, 0.60 + i * 3.08, 5.12, 2.88, 1.72, val, lbl, sub, col)

    # =========================================================================
    # SLIDE 3: TABLE OF CONTENTS
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_bg(s3)
    add_header(s3, "Agenda", "Table of Contents", 3, accent=C_CYAN)

    toc_left = [
        ("01", "Title Page", "System identity, deployment portals & highlights", "Slide 1"),
        ("02", "Abstract", "Executive summary & verified impact metrics", "Slide 2"),
        ("03", "Table of Contents", "Structured 13-slide academic roadmap", "Slide 3"),
        ("04", "Ch 1: Introduction", "Domain context, SLA urgency gap & modular scope", "Slide 4"),
        ("05", "Ch 2: Problem & Objectives", "Pain points solved & end-to-end goals", "Slide 5"),
        ("06", "Ch 3: Dataset Description", "Curated training split, live DB & clean_text()", "Slide 6"),
    ]
    toc_right = [
        ("07", "Ch 4: Tools & Technologies", "NLP, ML, FastAPI, SQLite, Streamlit & Tunnel stack", "Slide 7"),
        ("08", "Ch 5: Proposed Methodology", "Cloud-to-local workflow & iterative refinements", "Slide 8"),
        ("09", "Ch 6: Model Implementation", "RoBERTa/TF-IDF code, SLA rules, API & UI fixes", "Slide 9"),
        ("10", "Ch 7: Results & Evaluation", "Testing process, F1 benchmark & 19/19 pytest", "Slide 10"),
        ("11", "Ch 8: System Interface & Output", "Laptop/Desktop vs. Mobile responsive screenshots", "Slide 11"),
        ("12–13", "Ch 9: Conclusion & References", "Milestones achieved, roadmap & citations", "Slides 12–13"),
    ]

    for col_idx, rows in enumerate([toc_left, toc_right]):
        cx = 0.60 + col_idx * 6.20
        for r_idx, (num, title, desc, sl) in enumerate(rows):
            ry = 1.25 + r_idx * 0.94
            add_card(s3, cx, ry, 5.93, 0.80, fill=C_SURFACE, border=C_BORDER)
            nb = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx + 0.14), Inches(ry + 0.16), Inches(0.68), Inches(0.48))
            nb.fill.solid()
            nb.fill.fore_color.rgb = C_CARD
            nb.line.color.rgb = C_CYAN if col_idx == 0 else C_TEAL
            np = nb.text_frame.paragraphs[0]
            np.alignment = PP_ALIGN.CENTER
            np.text = num
            np.font.name = FONT_FAMILY
            np.font.size = Pt(11.5)
            np.font.bold = True
            np.font.color.rgb = C_CYAN if col_idx == 0 else C_TEAL

            tb = s3.shapes.add_textbox(Inches(cx + 0.94), Inches(ry + 0.10), Inches(3.85), Inches(0.62))
            tf = tb.text_frame
            tf.word_wrap = True
            p1 = tf.paragraphs[0]
            p1.text = title
            p1.font.name = FONT_FAMILY
            p1.font.size = Pt(12.5)
            p1.font.bold = True
            p1.font.color.rgb = C_WHITE
            p2 = tf.add_paragraph()
            p2.text = desc
            p2.font.name = FONT_FAMILY
            p2.font.size = Pt(10)
            p2.font.color.rgb = C_MUTED

            sb = s3.shapes.add_textbox(Inches(cx + 4.82), Inches(ry + 0.24), Inches(0.95), Inches(0.32))
            sp = sb.text_frame.paragraphs[0]
            sp.alignment = PP_ALIGN.RIGHT
            sp.text = sl
            sp.font.name = FONT_FAMILY
            sp.font.size = Pt(10)
            sp.font.bold = True
            sp.font.color.rgb = C_AMBER

    # =========================================================================
    # SLIDE 4: CHAPTER 1 - INTRODUCTION
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_bg(s4)
    add_header(s4, "Chapter 1", "Introduction & Modular System Architecture", 4, accent=C_CYAN)

    add_card(s4, 0.60, 1.22, 6.20, 5.62, fill=C_SURFACE, border=C_BORDER, accent_bar=C_CYAN)
    add_bullets(
        s4, 0.80, 1.40, 5.80, 5.25,
        "Why Automated Sentiment & SLA Triage Matters",
        [
            ("Queue Blindness in Traditional Support", "Standard FIFO inboxes treat urgent fraud alerts, legal threats, and minor shipping questions identically."),
            ("Need for Urgency-First Routing", "Support agents need severity tiers—Handle Immediately (High), Same-Day Follow-Up (Medium), and Standard Queue (Low)."),
            ("Privacy-Safe Role Separation", "Customers need simple ticket tracking (TKT-001) without seeing internal AI scores, confidence probabilities, or other users' complaints."),
            ("Resilient Dual-Model Inference", "Transformer models deliver contextual accuracy while a serialized Scikit-learn baseline ensures continuity offline."),
            ("Real-Time Cross-Portal Sync", "Public cloud submissions must reach the Agent Triage Desk within seconds via a persistent database & API layer."),
        ],
        heading_color=C_CYAN,
        heading_size=15,
        body_size=11.5,
        space_after=9,
    )

    add_card(s4, 7.05, 1.22, 5.68, 5.62, fill=C_SURFACE, border=C_BORDER, accent_bar=C_TEAL)
    add_bullets(
        s4, 7.25, 1.40, 5.28, 5.25,
        "Modular 5-Person Team Package Layout",
        [
            ("Member 1 — data/preprocess.py", "Normalizes text: lowercasing, URL/HTML/email stripping, punctuation cleaning & 10k-char cap."),
            ("Member 2 — ml/train.py", "Trains TF-IDF (1–2 ngrams) + Balanced Logistic Regression & exports artifacts/baseline_model.joblib."),
            ("Member 3 — nlp/predict.py", "Runs RoBERTa primary inference, offline fallback, and keyword + confidence urgency scoring."),
            ("Member 4 — backend/database.py & main.py", "Manages SQLite schema migrations, sequential TKT-XXX IDs, workflow statuses & 6 FastAPI endpoints."),
            ("Member 5 — frontend/*.py", "Customer Portal (app.py -> customer_portal.py), Agent Desk (agent_portal.py) & shared CSS/API bridge (ui_shared.py)."),
            ("Verification — tests/test_api.py", "19 automated unit, database, HTTP validation, and URL resolution tests via pytest."),
        ],
        heading_color=C_TEAL,
        heading_size=15,
        body_size=11.2,
        space_after=8,
    )

    # =========================================================================
    # SLIDE 5: CHAPTER 2 - PROBLEM STATEMENT AND OBJECTIVES
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_bg(s5)
    add_header(s5, "Chapter 2", "Problem Statement and Project Objectives", 5, accent=C_RED)

    # Left: Problem Statement
    add_card(s5, 0.60, 1.22, 5.65, 5.62, fill=C_SURFACE, border=C_RED, accent_bar=C_RED)
    add_bullets(
        s5, 0.80, 1.42, 5.25, 5.25,
        "Core Problems Identified",
        [
            ("Delayed Escalation of Critical Incidents", "Unfiltered ticket lists hide high-risk complaints (scams, chargebacks, data breaches, outages) under positive feedback."),
            ("Single-Model Fragility", "Online transformers fail under firewall/offline conditions, whereas tiny keyword/linear models miss nuanced phrasing."),
            ("Isolated Streamlit Cloud Containers", "Deploying frontend/app.py and frontend/agent_portal.py separately caused split local SQLite files with zero live sync."),
            ("UI Friction & Cluttered Tab Focus", "Default React Aria focus boxes, extra local ports (8501), and broken tel: call buttons reduced presentation polish."),
        ],
        heading_color=C_RED,
        heading_size=15,
        body_size=11.8,
        space_after=11,
    )

    # Right: 4 Structured Objective Cards
    objectives = [
        ("1. Dual-Engine Sentiment Classifier", "Use cardiffnlp/twitter-roberta-base-sentiment-latest as primary inference with automatic baseline TF-IDF fallback.", C_CYAN),
        ("2. SLA Urgency & Priority Escalation", "Score severity (0.0–1.0) using model confidence plus 24 High-urgency and 24 Medium-urgency indicator keywords.", C_AMBER),
        ("3. Split Cloud Portals & Simple Ticketing", "Auto-generate TKT-001 ticket IDs, capture optional callback phone numbers, and offer privacy-safe 'Track Your Request' status.", C_TEAL),
        ("4. Continuous Tunnel Sync & Polished UI", "Bridge cloud portals to FastAPI via Cloudflare HTTPS tunnel, auto-refresh queue every 3s, and remove tab focus boxes & broken links.", C_GREEN),
    ]
    for idx, (otitle, odesc, ocol) in enumerate(objectives):
        oy = 1.22 + idx * 1.44
        add_card(s5, 6.48, oy, 6.25, 1.29, fill=C_CARD, border=ocol)
        tb = s5.shapes.add_textbox(Inches(6.68), Inches(oy + 0.12), Inches(5.85), Inches(1.06))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = otitle
        p1.font.name = FONT_FAMILY
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = ocol
        p1.space_after = Pt(4)
        p2 = tf.add_paragraph()
        p2.text = odesc
        p2.font.name = FONT_FAMILY
        p2.font.size = Pt(11.2)
        p2.font.color.rgb = C_LIGHT

    # =========================================================================
    # SLIDE 6: CHAPTER 3 - DATASET DESCRIPTION
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_bg(s6)
    add_header(s6, "Chapter 3", "Dataset Description & Text Preprocessing Pipeline", 6, accent=C_AMBER)

    # Top Left: Native Chart 1 - Curated Dataset vs Live Telemetry
    add_card(s6, 0.60, 1.22, 6.35, 3.65, fill=C_SURFACE, border=C_BORDER)
    chart_data_ds = CategoryChartData()
    chart_data_ds.categories = ["Negative", "Neutral", "Positive"]
    chart_data_ds.add_series("Curated Benchmark (n=50)", (20, 15, 15))
    chart_data_ds.add_series("Live DB Telemetry (n=73)", (41, 18, 14))
    cf = s6.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.75), Inches(1.32), Inches(6.05), Inches(3.45), chart_data_ds
    )
    ch = cf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = "Class Distribution: Benchmark Corpus vs. Live SQLite DB"
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(12)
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

    # Bottom Left: Live Production SLA Split Summary
    add_card(s6, 0.60, 5.02, 6.35, 1.82, fill=C_CARD, border=C_TEAL)
    add_bullets(
        s6, 0.80, 5.14, 5.95, 1.60,
        "Live Production Telemetry (backend/complaints.db — 73 Logged Tickets)",
        [
            ("Urgency Breakdown", "44 High (60.3%)  |  2 Medium (2.7%)  |  27 Low (37.0%)"),
            ("Train/Val Split (SAMPLE_DATA)", "75% Train (37 samples) / 25% Stratified Validation (13 samples), random_state=42"),
            ("Pretrained Transformer Context", "RoBERTa backbone pretrained on ~124M tweets & fine-tuned on TweetEval sentiment."),
        ],
        heading_color=C_TEAL,
        heading_size=12,
        body_size=10.5,
        space_after=4,
    )

    # Right: Preprocessing Stages Card
    add_card(s6, 7.15, 1.22, 5.58, 5.62, fill=C_SURFACE, border=C_BORDER, accent_bar=C_AMBER)
    add_bullets(
        s6, 7.35, 1.42, 5.18, 5.25,
        "Text Normalization Steps (data/preprocess.py)",
        [
            ("1. Defensive Type & Null Guard", "Handles None safely (returns '') and coerces non-string inputs (e.g. integers) to str."),
            ("2. DOS / Memory Length Cap", "Truncates oversized payloads at MAX_TEXT_LENGTH = 10,000 characters prior to regex."),
            ("3. Lowercasing", "Converts all text to lowercase to normalize casing variance before TF-IDF & keyword scan."),
            ("4. URL, HTML & Email Stripping", "Pre-compiled regex strips http/www URLs, <tags>, and email addresses cleanly."),
            ("5. Punctuation-to-Space Mapping", "Translates ASCII punctuation into spaces rather than deleting it, preventing words from merging."),
            ("6. Whitespace Collapse", "Condenses repeated spaces/newlines/tabs into single spaces and trims ends."),
        ],
        heading_color=C_AMBER,
        heading_size=14.5,
        body_size=11.2,
        space_after=9,
    )

    # =========================================================================
    # SLIDE 7: CHAPTER 4 - TOOLS AND TECHNOLOGIES USED
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_bg(s7)
    add_header(s7, "Chapter 4", "Tools and Technologies Stack", 7, accent=C_PURPLE)

    tech_cards = [
        (
            "Deep Learning & NLP",
            C_CYAN,
            [
                ("Transformers >= 4.40 & PyTorch >= 2.2", "Runs cardiffnlp/twitter-roberta-base-sentiment-latest locally."),
                ("Offline Cache Priority", "Attempts local_files_only=True first for zero network lag."),
            ],
        ),
        (
            "Classical ML Baseline",
            C_AMBER,
            [
                ("Scikit-learn >= 1.4 & Joblib >= 1.3", "TfidfVectorizer (1–2 ngrams, 2500 features) + Balanced LogisticRegression (C=1.5)."),
                ("Serialized Fallback", "Instant artifact loading from artifacts/baseline_model.joblib."),
            ],
        ),
        (
            "REST API & Validation",
            C_TEAL,
            [
                ("FastAPI >= 0.110 & Uvicorn >= 0.29", "6 REST endpoints with Swagger Docs (/docs) and lifespan model warmup."),
                ("Pydantic >= 2.6 & CORS", "Strict schema validation returning HTTP 400/404/422 on invalid input."),
            ],
        ),
        (
            "Database & Persistence",
            C_GREEN,
            [
                ("SQLite3 (backend/complaints.db)", "Zero-config transactional DB storing sentiment, urgency, phone & status."),
                ("Safe Schema Migrations", "Auto-adds reference_id (TKT-XXX), phone_number, and status columns."),
            ],
        ),
        (
            "Frontend & Live Ingress",
            C_PURPLE,
            [
                ("Streamlit >= 1.37 & Plotly >= 5.20", "Split Customer & Agent apps with @st.fragment(run_every=3) auto-sync."),
                ("Cloudflare Quick Tunnel + GitHub CI", "Exposes local port 8000 over HTTPS to Streamlit Community Cloud."),
            ],
        ),
        (
            "Testing & Verification",
            C_RED,
            [
                ("Pytest >= 8.1 & HTTPX >= 0.27", "Runs 19 unit, DB, API TestClient, and URL-resolution tests cleanly."),
                ("Browser & Health Checks", "Verified Desktop (1440×900) & Mobile (390×844) views + /health 200 OK."),
            ],
        ),
    ]

    for idx, (ctitle, ccol, citems) in enumerate(tech_cards):
        col = idx % 3
        row = idx // 3
        cx = 0.60 + col * 4.10
        cy = 1.25 + row * 2.86
        add_card(s7, cx, cy, 3.92, 2.66, fill=C_SURFACE, border=C_BORDER, accent_bar=ccol)
        add_bullets(s7, cx + 0.16, cy + 0.16, 3.60, 2.38, ctitle, citems, heading_color=ccol, heading_size=13.5, body_size=10.8, space_after=8)

    # =========================================================================
    # SLIDE 8: CHAPTER 5 - PROPOSED METHODOLOGY
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_bg(s8)
    add_header(s8, "Chapter 5", "Proposed Methodology & Cloud-to-Local Sync Workflow", 8, accent=C_TEAL)

    # 6-Step Horizontal Pipeline Flow
    steps = [
        ("1. Customer Intake", "Streamlit Cloud\nTopic + Text + Phone\nGenerates TKT-XXX", C_TEAL),
        ("2. HTTPS Ingress", "Cloudflare Tunnel\ntrycloudflare.com\n-> Port 8000", C_CYAN),
        ("3. Preprocessing", "clean_text()\nRegex Strip + Space\nPunctuation Map", C_AMBER),
        ("4. Dual NLP Model", "RoBERTa Primary\nTF-IDF Fallback\nConfidence (0–1)", C_PURPLE),
        ("5. SLA Triage Rule", "24 High / 24 Med\nKeywords + Score\nHigh / Med / Low", C_RED),
        ("6. Agent Auto-Sync", "SQLite + FastAPI\n3s @st.fragment\nStatus -> Tracker", C_GREEN),
    ]
    for idx, (stitle, sdesc, scol) in enumerate(steps):
        sx = 0.60 + idx * 2.05
        add_card(s8, sx, 1.32, 1.88, 2.05, fill=C_CARD, border=scol, accent_bar=scol)
        tb = s8.shapes.add_textbox(Inches(sx + 0.08), Inches(1.46), Inches(1.72), Inches(1.80))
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
            arr = s8.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(sx + 1.90), Inches(2.22), Inches(0.13), Inches(0.24))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_MUTED
            arr.line.fill.background()

    # Bottom Engineering Walkthrough (Dot-to-Dot Refinements Applied)
    add_card(s8, 0.60, 3.60, 12.13, 3.24, fill=C_SURFACE, border=C_BORDER, accent_bar=C_CYAN)
    add_bullets(
        s8, 0.82, 3.78, 11.70, 2.95,
        "Iterative Architectural Refinements Completed Dot-to-Dot",
        [
            ("Unified Single Customer Entry & Dedicated Agent Portal", "Eliminated duplicate local port 8501 portal; connected deployed Streamlit Cloud Customer Portal directly to local/cloud Agent Portal via shared FastAPI backend."),
            ("Zero-Config API Resolution Waterfall (get_api_base_url)", "Checks API_BASE_URL env var -> st.secrets -> local 127.0.0.1:8000 (2ms) -> frontend/live_backend.json tunnel URL automatically."),
            ("Bidirectional Workflow Synchronization", "Customer receives TKT-001 on submit; Agent updates status (Received -> In Review -> Escalated -> Resolved); Customer sees real-time progress bar on Track tab."),
            ("Production UX Cleanups", "Replaced manual Refresh dependency with 3s @st.fragment auto-sync, removed non-functional tel: Call button while preserving phone numbers, and flattened React Aria tab styling."),
        ],
        heading_color=C_CYAN,
        heading_size=14,
        body_size=11.2,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 9: CHAPTER 6 - MODEL IMPLEMENTATION & ENGINEERING DETAILS
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_bg(s9)
    add_header(s9, "Chapter 6", "Model, API & Frontend Implementation Details", 9, accent=C_CYAN)

    impl_panels = [
        (
            "1. Dual NLP Pipeline (nlp/predict.py)",
            C_CYAN,
            [
                ("Primary Model", "cardiffnlp/twitter-roberta-base-sentiment-latest (512-char input cap; local_files_only=True first)."),
                ("Fallback Model", "TfidfVectorizer (1–2 ngrams, sublinear_tf=True, max_features=2500) + LogisticRegression (C=1.5, balanced)."),
                ("Edge Guard", "Empty/whitespace text returns Neutral, 0.0 confidence, Low urgency (rule_based_fallback)."),
            ],
        ),
        (
            "2. Urgency SLA Engine (compute_urgency)",
            C_AMBER,
            [
                ("Base Score", "Negative -> conf;  Neutral -> 0.35 * conf;  Positive -> 0.05."),
                ("Keyword Boost", "+0.35 if High keyword matched (24 terms: fraud, sue, breach, scam, unauthorized); +0.15 if Med (24 terms)."),
                ("Classification", "Positive without High keyword -> Low;  High kw or score >= 0.70 -> High;  Med kw or >= 0.35 -> Medium."),
            ],
        ),
        (
            "3. FastAPI & SQLite Schema (backend/*.py)",
            C_TEAL,
            [
                ("6 REST Endpoints", "GET /health, POST /predict, POST /predict/batch, GET /history, GET /complaints/{ref}, PATCH /complaints/{ref}/status."),
                ("Schema & Validation", "complaints table tracks reference_id (TKT-001), phone_number, status; enforces HTTP 400/404/422."),
                ("History & Analytics", "Aggregates sentiment/urgency counts, average confidence, negative_ratio & high_urgency_ratio."),
            ],
        ),
        (
            "4. React Aria CSS & Portal Logic (frontend/*.py)",
            C_PURPLE,
            [
                ("React Aria Fix (Streamlit 1.67)", "Targeted [role='tablist'], [data-testid='stTab'], [role='tab'], and .react-aria-SelectionIndicator across :focus/:focus-visible/hover."),
                ("Tab Visual Outcome", "Removed dark #1e293b rectangle & focus ring while preserving white labels and #38bdf8 cyan active underline."),
                ("Security & Live Sync", "Customer portal masks internal AI scores; Agent portal runs @st.fragment(run_every=3) with Auto-Sync toggle."),
            ],
        ),
    ]

    for idx, (ptitle, pcol, pitems) in enumerate(impl_panels):
        col = idx % 2
        row = idx // 2
        px = 0.60 + col * 6.20
        py = 1.24 + row * 2.86
        add_card(s9, px, py, 5.93, 2.68, fill=C_SURFACE, border=C_BORDER, accent_bar=pcol)
        add_bullets(s9, px + 0.18, py + 0.16, 5.57, 2.40, ptitle, pitems, heading_color=pcol, heading_size=13.5, body_size=10.8, space_after=7)

    # =========================================================================
    # SLIDE 10: CHAPTER 7 - RESULTS AND PERFORMANCE EVALUATION
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_bg(s10)
    add_header(s10, "Chapter 7", "Testing Methodology, Verification & Model Results", 10, accent=C_GREEN)

    # Left: Native Model Comparison Bar Chart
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

    # Bottom Left: Live Production & Endpoint Check Box
    add_card(s10, 0.60, 4.98, 5.85, 1.86, fill=C_CARD, border=C_CYAN)
    add_bullets(
        s10, 0.78, 5.10, 5.49, 1.65,
        "How We Tested End-to-End (Verified Results)",
        [
            ("Offline Regression (pytest)", "HF_HUB_OFFLINE=1 & TRANSFORMERS_OFFLINE=1 -> 19 / 19 PASSED in 41.22s."),
            ("Live Tunnel & Port Audit", "Cloudflare /health returned 200 OK; only ports 8000 & 8502 open (8501 retired)."),
            ("Production Confidence", "73 logged live customer complaints averaged 89.62% model confidence."),
        ],
        heading_color=C_CYAN,
        heading_size=12.5,
        body_size=10.5,
        space_after=4,
    )

    # Right: Automated Test Suite Table (19/19 Pytest Cases)
    add_card(s10, 6.65, 1.22, 6.08, 5.62, fill=C_SURFACE, border=C_GREEN, accent_bar=C_GREEN)
    th_tb = s10.shapes.add_textbox(Inches(6.85), Inches(1.38), Inches(5.68), Inches(0.40))
    th_p = th_tb.text_frame.paragraphs[0]
    th_p.text = "Automated Test Suite Breakdown (tests/test_api.py — 19 / 19 Passed)"
    th_p.font.name = FONT_FAMILY
    th_p.font.size = Pt(13.5)
    th_p.font.bold = True
    th_p.font.color.rgb = C_GREEN

    table_shape = s10.shapes.add_table(6, 3, Inches(6.85), Inches(1.86), Inches(5.68), Inches(4.76))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(1.65)
    tbl.columns[1].width = Inches(3.15)
    tbl.columns[2].width = Inches(0.88)

    rows_data = [
        ("Test Suite", "What Was Tested (Methodology & Assertions)", "Result"),
        ("1. TestPreprocess\n(4 Unit Tests)", "Normal text normalization, URL/HTML/email removal, None/int/empty guards, 10,000-char truncation.", "4 / 4\nPASSED"),
        ("2. TestModelInference\n(4 Unit Tests)", "High-urgency keyword trigger (sue/lawyer/fraud), Positive low-urgency safeguard, empty & negative outputs.", "4 / 4\nPASSED"),
        ("3. TestDatabase\n(2 DB Tests)", "Isolated SQLite temp_db inserts, TKT-XXX refs, batch insert, and analytics aggregation totals.", "2 / 2\nPASSED"),
        ("4. TestAPIEndpoints\n(8 HTTP Tests)", "TestClient /health (200), /predict, 400 empty, 422 missing body, /predict/batch, /history filter, ticket lookup/patch, 404.", "8 / 8\nPASSED"),
        ("5. URL Resolution\n(1 Config Test)", "get_api_base_url() env/secrets precedence + live_backend.json + module import verification.", "1 / 1\nPASSED"),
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
            p.font.size = Pt(10.5 if r_i == 0 else 10)
            p.font.bold = (r_i == 0 or c_i in (0, 2))
            p.font.color.rgb = C_CYAN if r_i == 0 else (C_GREEN if c_i == 2 else C_LIGHT)

    # =========================================================================
    # SLIDE 11: CHAPTER 8 - SYSTEM INTERFACE & OUTPUT (DESKTOP VS MOBILE)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_bg(s11)
    add_header(s11, "Chapter 8", "System Interface & Output: Laptop/Desktop vs. Mobile View", 11, accent=C_CYAN)

    # Left Panel: Laptop / Desktop View (1440 x 900)
    add_card(s11, 0.60, 1.22, 6.35, 5.62, fill=C_SURFACE, border=C_CYAN, accent_bar=C_CYAN)
    ltb = s11.shapes.add_textbox(Inches(0.80), Inches(1.34), Inches(5.95), Inches(0.36))
    lp = ltb.text_frame.paragraphs[0]
    lp.text = "💻  Desktop / Laptop View (1440 × 900) — Multi-Column Layout"
    lp.font.name = FONT_FAMILY
    lp.font.size = Pt(13.5)
    lp.font.bold = True
    lp.font.color.rgb = C_CYAN

    s11.shapes.add_picture(str(laptop_png), Inches(0.82), Inches(1.74), width=Inches(5.90))

    add_bullets(
        s11, 0.80, 5.62, 5.95, 1.15,
        None,
        [
            ("Wide 1180px Split Grid", "Left intake form + right 'How It Works' card; Agent Desktop spans 4 KPI tiles & 2-col Plotly charts."),
            ("Live Status & Flat Tabs", "Shows 'Support Desk Online' + borderless React Aria tabs with #38bdf8 active underline."),
        ],
        body_size=10.2,
        space_after=3,
    )

    # Right Panel: Mobile Phone Views (390 x 844)
    add_card(s11, 7.12, 1.22, 5.61, 5.62, fill=C_SURFACE, border=C_TEAL, accent_bar=C_TEAL)
    rtb = s11.shapes.add_textbox(Inches(7.30), Inches(1.34), Inches(5.25), Inches(0.36))
    rp = rtb.text_frame.paragraphs[0]
    rp.text = "📱  Mobile Phone View (390 × 844) — Customer & Agent Portals"
    rp.font.name = FONT_FAMILY
    rp.font.size = Pt(13.5)
    rp.font.bold = True
    rp.font.color.rgb = C_TEAL

    s11.shapes.add_picture(str(phone_cust_png), Inches(7.52), Inches(1.76), height=Inches(3.72))
    s11.shapes.add_picture(str(phone_agent_png), Inches(10.08), Inches(1.76), height=Inches(3.72))

    # Labels under phones
    c_lbl = s11.shapes.add_textbox(Inches(7.30), Inches(5.54), Inches(2.20), Inches(0.24))
    cp = c_lbl.text_frame.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    cp.text = "Customer Portal (Mobile)"
    cp.font.name = FONT_FAMILY
    cp.font.size = Pt(9.5)
    cp.font.bold = True
    cp.font.color.rgb = C_TEAL

    a_lbl = s11.shapes.add_textbox(Inches(9.86), Inches(5.54), Inches(2.20), Inches(0.24))
    ap = a_lbl.text_frame.paragraphs[0]
    ap.alignment = PP_ALIGN.CENTER
    ap.text = "Agent Triage Portal (Mobile)"
    ap.font.name = FONT_FAMILY
    ap.font.size = Pt(9.5)
    ap.font.bold = True
    ap.font.color.rgb = C_CYAN

    add_bullets(
        s11, 7.30, 5.82, 5.25, 0.95,
        None,
        [
            ("Single-Column Auto-Stack", "Columns stack vertically cleanly; Auto-Sync (3s) toggle & Refresh Queue span full touch width."),
            ("Horizontal Tab Overflow", "4 Agent tabs scroll smoothly horizontally without wrapping or overlap on 390px screens."),
        ],
        body_size=10.2,
        space_after=3,
    )

    # =========================================================================
    # SLIDE 12: CHAPTER 9 - CONCLUSION AND FUTURE SCOPE
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_bg(s12)
    add_header(s12, "Chapter 9", "Conclusion and Future Enhancement Roadmap", 12, accent=C_PURPLE)

    add_card(s12, 0.60, 1.24, 5.95, 5.60, fill=C_SURFACE, border=C_GREEN, accent_bar=C_GREEN)
    add_bullets(
        s12, 0.80, 1.44, 5.55, 5.20,
        "Conclusion — Project Milestones Delivered",
        [
            ("End-to-End Modular Codebase", "Cleanly separated data/, ml/, nlp/, backend/, frontend/, and tests/ modules synced on GitHub main (commit b1da059)."),
            ("High-Accuracy + Resilient NLP", "RoBERTa achieved 100.0% validation accuracy (vs 53.85% TF-IDF baseline) while preserving offline inference continuity."),
            ("Synchronized Dual Portals", "Live Customer Cloud Portal connects seamlessly to Agent Triage Portal via Cloudflare HTTPS tunnel + 3s @st.fragment auto-refresh."),
            ("Polished, Verified Delivery", "19 / 19 pytest assertions passed in 41.22s; flat React Aria tab CSS and Desktop/Mobile responsiveness visually verified."),
        ],
        heading_color=C_GREEN,
        heading_size=14.5,
        body_size=11.5,
        space_after=10,
    )

    add_card(s12, 6.78, 1.24, 5.95, 5.60, fill=C_SURFACE, border=C_PURPLE, accent_bar=C_PURPLE)
    add_bullets(
        s12, 6.98, 1.44, 5.55, 5.20,
        "Future Scope — Production Scale-Up Plan",
        [
            ("Managed Cloud Database & Backend", "Migrate SQLite + local tunnel to managed PostgreSQL (Supabase/Neon) and containerize FastAPI on Cloud Run / Render for 24/7 uptime."),
            ("Programmable WebRTC Voice Callback", "Integrate Twilio Voice or Plivo APIs if browser-embedded outbound agent calling is needed later."),
            ("Multilingual Complaint Detection", "Adopt XLM-RoBERTa to natively classify Hindi, Hinglish, and regional customer complaints without translation loss."),
            ("Auth, RBAC & SLA Alerting", "Add agent login roles, automated Slack/email alerts for High-urgency breaches, and fine-tuning on real historical tickets."),
        ],
        heading_color=C_PURPLE,
        heading_size=14.5,
        body_size=11.5,
        space_after=10,
    )

    # =========================================================================
    # SLIDE 13: REFERENCES
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_bg(s13)
    add_header(s13, "References", "Academic, Framework & Infrastructure References", 13, accent=C_TEAL)

    add_card(s13, 0.60, 1.24, 12.13, 5.60, fill=C_SURFACE, border=C_BORDER, accent_bar=C_TEAL)
    refs = [
        ("[1]  Barbieri, F., Camacho-Collados, J., et al. (2020).", "TweetEval: Unified Benchmark and Comparative Evaluation for Tweet Classification (cardiffnlp/twitter-roberta-base-sentiment-latest). EMNLP Findings."),
        ("[2]  Liu, Y., Ott, M., Goyal, N., et al. (2019).", "RoBERTa: A Robustly Optimized BERT Pretraining Approach. arXiv:1907.11692."),
        ("[3]  Pedregosa, F., Varoquaux, G., et al. (2011).", "Scikit-learn: Machine Learning in Python (TfidfVectorizer & LogisticRegression Pipeline). JMLR 12, pp. 2825–2830."),
        ("[4]  Wolf, T., Debut, L., et al. (2020).", "Transformers: State-of-the-Art Natural Language Processing. Hugging Face / EMNLP System Demonstrations."),
        ("[5]  Ramírez, S. (2018).", "FastAPI & Pydantic: High-Performance Asynchronous Python REST APIs and Schema Validation. https://fastapi.tiangolo.com/"),
        ("[6]  Streamlit Inc. (2024–2026).", "Streamlit Community Cloud, @st.fragment Partial Reruns & React Aria Tab Architecture. https://docs.streamlit.io/"),
        ("[7]  Plotly Technologies Inc. & SQLite Consortium.", "Interactive Data Visualization (Plotly Python) and Embedded Transactional Storage (SQLite 3)."),
        ("[8]  Cloudflare Inc. & Pytest Team.", "Cloudflare Tunnel (cloudflared) Zero-Trust HTTP Ingress & Pytest Automated Integration Suite (httpx TestClient)."),
        ("[9]  Project Source & Live Deployments.", "GitHub: github.com/Hunter882/customer-complaint-sentiment  |  Customer & Agent Portals on Streamlit Cloud."),
    ]
    add_bullets(s13, 0.86, 1.44, 11.60, 5.20, "Citations & Technical Resources", refs, heading_color=C_TEAL, heading_size=14.5, body_size=11.0, space_after=6)

    prs.save(OUT_PPTX)
    return OUT_PPTX


if __name__ == "__main__":
    out = build_deck()
    print(f"Generated 13-slide presentation at: {out}")
