import csv
import io
from pathlib import Path

from scanforge.evidence import confidence_for
from scanforge.fixes import fix_for
from scanforge.pages import add_menu, box, layout
from scanforge.store import level, runs

def send(handler, body, kind, filename=None):
    handler.send_response(200)
    handler.send_header("Content-Type", f"{kind}; charset=utf-8")
    if filename:
        handler.send_header("Content-Disposition", f'attachment; filename="{filename}"')
    handler.end_headers()
    handler.wfile.write(body)

def csv_report(run):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Target", "Date", "Score", "Severity", "Finding", "Confidence", "Fix"])
    for finding in run["findings"]:
        writer.writerow([run["target"], run["at"], run["score"], level(finding), finding,
                         confidence_for(finding), fix_for(finding)])
    return out.getvalue().encode("utf-8-sig")

def download(handler):
    data, report = runs(), Path("report.html")
    if handler.path == "/download/report" and report.exists():
        return send(handler, report.read_bytes(), "text/html", "scanforge-report.html")
    if handler.path == "/download/csv" and data:
        return send(handler, csv_report(data[0]), "text/csv", "scanforge-results.csv")
    if data:
        latest = data[0]
        content = (f"<p><b>Latest scan:</b> {latest['target']}<br>{latest['at']} | Score {latest['score']}/100 | "
                   f"{len(latest['findings'])} findings</p>"
                   '<p><a class="btn" href="/download/report">Full report (HTML)</a></p>'
                   '<p><a class="btn" href="/download/csv">Results (CSV)</a></p>'
                   "<p><small>For a PDF, open the downloaded report, press Ctrl+P (Cmd+P on Mac) and choose Save to PDF.</small></p>")
    else:
        content = "No scans yet. Run a scan first."
    page = add_menu(layout("Download", "Save your latest scan results.", box(content)))
    send(handler, page.encode("utf-8"), "text/html")
