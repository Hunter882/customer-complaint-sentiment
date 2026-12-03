"""Script to export conversation history excluding PowerPoint presentation drafts and tangents."""

import json
import re
from datetime import datetime
from pathlib import Path

TRANSCRIPT_PATH = Path(r"C:\Users\adity\.gemini\antigravity\brain\d45cb1bc-e529-453d-9777-37b240a56e56\.system_generated\logs\transcript.jsonl")
OUT_DIR = Path(r"C:\Users\adity\.gemini\antigravity\scratch\customer_complaint_sentiment")
MD_OUT = OUT_DIR / "chat_transcript.md"
HTML_OUT = OUT_DIR / "chat_transcript.html"

EXCLUDE_PATTERNS = [
    r"Slide 1:",
    r"Customer_Complaint_Sentiment_System\.pptx",
    r"presentation\.html",
    r"ऑन्कोलॉजी",
    r"cancer",
    r"deck tailored for your team",
    r"तैयार की गई प्रेजेंटेशन फ़ाइलें",
    r"स्लाइड 1:"
]

def clean_user_text(text: str) -> str:
    """Strip system XML tags from user input for clean reading."""
    if not text:
        return ""
    text = re.sub(r"<voice_instructions>[\s\S]*?</voice_instructions>", "", text)
    text = re.sub(r"<talker_agent_context>[\s\S]*?</talker_agent_context>", "", text)
    text = re.sub(r"</?USER_REQUEST>", "", text)
    text = re.sub(r"<USER_SETTINGS_CHANGE>[\s\S]*?</USER_SETTINGS_CHANGE>", "", text)
    text = re.sub(r"<ADDITIONAL_METADATA>[\s\S]*?</ADDITIONAL_METADATA>", "", text)
    return text.strip()

def should_exclude(text: str) -> bool:
    """Check if message content contains excluded topics like presentation slides."""
    for pattern in EXCLUDE_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def export():
    messages = []
    
    with open(TRANSCRIPT_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except Exception:
                continue
            
            source = data.get("source")
            msg_type = data.get("type")
            content = data.get("content", "")
            created_at = data.get("created_at", "")
            
            if source == "USER_EXPLICIT" and msg_type == "USER_INPUT":
                cleaned = clean_user_text(content)
                if cleaned and not should_exclude(cleaned):
                    # Also skip short voice artifacts
                    if cleaned.lower() not in ("that's it.", "take", "study cancers", "study cancers you know that"):
                        messages.append({
                            "role": "User",
                            "time": created_at,
                            "content": cleaned
                        })
            elif source == "MODEL" and msg_type in ("PLANNER_RESPONSE", "GENERIC"):
                if content and isinstance(content, str) and content.strip():
                    if not should_exclude(content):
                        messages.append({
                            "role": "Assistant (Antigravity)",
                            "time": created_at,
                            "content": content.strip()
                        })

    # Generate Markdown Output
    md_lines = [
        "# 🛡️ Customer Complaint Sentiment Detection System — Chat & Handover Log",
        "",
        "> **Note:** PowerPoint presentation slides and tangential notes have been excluded as requested.",
        "",
        f"- **Project Directory:** `C:\\Users\\adity\\.gemini\\antigravity\\scratch\\customer_complaint_sentiment`",
        f"- **Export Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Key Topics Covered:** Project Goals, 5-Person Architecture, Model Pipeline, Bug Fixes & Setup Guide",
        "",
        "---",
        ""
    ]

    for msg in messages:
        role = msg["role"]
        t = msg["time"]
        content = msg["content"]
        icon = "👤" if role == "User" else "🤖"
        md_lines.append(f"### {icon} {role}  `[{t}]`")
        md_lines.append("")
        md_lines.append(content)
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")

    with open(MD_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    # Generate Styled HTML Output
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chat Transcript - Customer Complaint Sentiment System</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: #0f172a;
            color: #f8fafc;
            line-height: 1.6;
            margin: 0;
            padding: 32px 16px;
        }}
        .container {{
            max-width: 960px;
            margin: 0 auto;
        }}
        .header {{
            background: #1e293b;
            padding: 24px;
            border-radius: 12px;
            margin-bottom: 24px;
            border: 1px solid #334155;
        }}
        .header h1 {{
            margin: 0 0 12px 0;
            color: #38bdf8;
            font-size: 1.8rem;
        }}
        .notice {{
            background: rgba(56, 189, 248, 0.1);
            border-left: 4px solid #38bdf8;
            padding: 8px 16px;
            border-radius: 4px;
            margin-bottom: 16px;
            color: #cbd5e1;
            font-size: 0.95rem;
        }}
        .meta {{
            color: #94a3b8;
            font-size: 0.9rem;
        }}
        .message {{
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 16px;
        }}
        .message.user {{
            border-left: 4px solid #38bdf8;
        }}
        .message.assistant {{
            border-left: 4px solid #22c55e;
        }}
        .author {{
            font-weight: bold;
            font-size: 1.05rem;
            margin-bottom: 12px;
            display: flex;
            justify-content: space-between;
        }}
        .author.user {{ color: #38bdf8; }}
        .author.assistant {{ color: #22c55e; }}
        .time {{
            font-size: 0.8rem;
            color: #64748b;
            font-weight: normal;
        }}
        pre, code {{
            background: #090d16;
            color: #38bdf8;
            border-radius: 6px;
            font-family: Consolas, monospace;
        }}
        pre {{
            padding: 12px;
            overflow-x: auto;
        }}
        code {{
            padding: 2px 6px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 16px 0;
        }}
        th, td {{
            border: 1px solid #334155;
            padding: 10px 14px;
            text-align: left;
        }}
        th {{
            background: #090d16;
            color: #38bdf8;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛡️ Chat Transcript Export</h1>
            <div class="notice">
                ℹ️ <strong>Filtered Export:</strong> PowerPoint presentation drafts and slides have been excluded.
            </div>
            <div class="meta">
                <p><strong>Project:</strong> Customer Complaint Sentiment Detection System</p>
                <p><strong>Export Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Total Relevant Messages:</strong> {len(messages)}</p>
            </div>
        </div>
"""

    for msg in messages:
        role = msg["role"]
        t = msg["time"]
        content = msg["content"]
        role_class = "user" if role == "User" else "assistant"
        icon = "👤" if role == "User" else "🤖"
        
        formatted = content.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
        html_content += f"""
        <div class="message {role_class}">
            <div class="author {role_class}">
                <span>{icon} {role}</span>
                <span class="time">{t}</span>
            </div>
            <div class="content">{formatted}</div>
        </div>
"""

    html_content += """
    </div>
</body>
</html>
"""

    with open(HTML_OUT, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Filtered export complete. Messages included: {len(messages)}")

if __name__ == "__main__":
    export()
