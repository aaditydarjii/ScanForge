from scanforge.store import record, save_page
from scanforge.analysis import analysis_html
from datetime import datetime
from html import escape
from pathlib import Path

from scanforge.evidence import confidence_for, evidence_for
from scanforge.fixes import fix_for
from scanforge.ui import STYLE

COLOURS = {"High": "#b4232c", "Medium": "#b7791f", "Low": "#2c5282", "Info": "#718096"}
ORDER = list(COLOURS)

def level_for(finding):
    if finding.startswith("[POSSIBLE"):
        return "High"
    if finding.startswith(("[WEAK", "[DIRECTORY", "[OPEN", "[CERTIFICATE")):
        return "Medium"
    if finding.startswith("[MISSING]"):
        return "Low"
    return "Info"

def card(finding):
    level = level_for(finding)
    colour = COLOURS[level]
    title, _, pages = finding.partition(" (on ")
    tag, _, detail = title.partition("] ")
    name = tag.lstrip("[").capitalize().replace("xss", "XSS").replace("sqli", "SQL injection")
    where = f"<details><summary>Affected pages</summary>{escape(pages.rstrip(')'))}</details>" if pages else ""
    return (f'<div class="card" style="border-left-color:{colour}">'
            f'<span class="badge" style="color:{colour}">{level} severity</span>'
            f'<p><b>{escape(name)}:</b> {escape(detail)}</p>'
            f'<p><small>Confidence: {confidence_for(finding)} | Evidence: {escape(evidence_for(finding))}</small></p>'
            f'<p><b>Fix:</b> {escape(fix_for(finding))}</p>{where}</div>')

def save_report(url, status, findings):
    record(url, findings)
    ranked = sorted(findings, key=lambda f: ORDER.index(level_for(f)))
    tiles = "".join(
        f'<div class="tile"><b style="color:{colour}">{sum(level_for(f) == level for f in findings)}</b>{level}</div>'
        for level, colour in COLOURS.items()
    )
    cards = "".join(card(f) for f in ranked)
    page = f"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ScanForge Report</title>
{STYLE}
<main>
<h1>ScanForge Report</h1>
<div class="line"></div>
<div class="box">
<b>Target:</b> {escape(url)}<br>
<b>Status:</b> {status}<br>
<b>Scanned:</b> {datetime.now():%d %b %Y, %H:%M}
</div>
{analysis_html(findings)}
<div class="tiles">{tiles}</div>
<h2>Findings ({len(findings)})</h2>
{cards}
</main>
"""
    path = Path("report.html")
    path.write_text(page, encoding="utf-8")
    save_page(page)
    return path.resolve()
