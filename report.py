from evidence import confidence_for, evidence_for
from fixes import fix_for
from datetime import datetime
from html import escape
from pathlib import Path

COLOURS = {"[OPEN": "#d97706", "[DIRECTORY": "#d97706", "[WEAK": "#d97706", "[MISSING]": "#2563eb"}

def card(finding):
    colour = "#6b7280"
    level = "Info"
    if finding.startswith("[POSSIBLE"):
        level, colour = "High", "#dc2626"
    elif finding.startswith(("[WEAK", "[DIRECTORY", "[OPEN")):
        level = "Medium"
    elif finding.startswith("[MISSING]"):
        level = "Low"
    for tag, value in COLOURS.items():
        if finding.startswith(tag):
            colour = value
    return (f'<div style="background:#1f2937;padding:14px;margin:10px 0;'
            f'border-left:6px solid {colour}">'
            f'<b style="color:{colour}">{level}</b><br>{escape(finding)}<br><small>Confidence: {confidence_for(finding)}<br>Evidence: {escape(evidence_for(finding))}<br>Fix: {escape(fix_for(finding))}</small></div>')

def save_report(url, status, findings):
    cards = "".join(card(f) for f in findings)
    page = f"""<!doctype html>
<meta charset="utf-8">
<title>ScanForge Report</title>
<body style="background:#111827;color:#f3f4f6;font-family:sans-serif;padding:30px">
<h1>ScanForge Report</h1>
<p>Target: {escape(url)}</p>
<p>Status: {status}</p>
<p>Scanned: {datetime.now():%d-%m-%Y %H:%M:%S}</p>
<h2>Findings: {len(findings)}</h2>
{cards}
</body>
"""
    path = Path("report.html")
    path.write_text(page, encoding="utf-8")
    return path.resolve()
