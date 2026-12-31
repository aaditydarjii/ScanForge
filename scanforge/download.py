from scanforge.pdf import pdf_report
from pathlib import Path

from scanforge.fixes import fix_for
from scanforge.pages import add_menu, box, layout
from scanforge.store import level, page_for, runs

def send(handler, body, kind, filename=None):
    handler.send_response(200)
    handler.send_header("Content-Type", f"{kind}; charset=utf-8")
    if filename:
        handler.send_header("Content-Disposition", f'attachment; filename="{filename}"')
    handler.end_headers()
    handler.wfile.write(body)

def one_run(handler, run_id, kind):
    run = next((r for r in runs() if r["id"] == run_id), None)
    if run and kind == "html" and page_for(run_id):
        return send(handler, page_for(run_id).encode("utf-8"), "text/html", f"scanforge-scan-{run_id}.html")
    if run and kind == "pdf":
        return send(handler, pdf_report(run), "application/pdf", f"scanforge-scan-{run_id}.pdf")
    handler.send_error(404)

def download(handler):
    parts = handler.path.strip("/").split("/")
    if len(parts) == 4 and parts[1] == "run" and parts[2].isdigit():
        return one_run(handler, int(parts[2]), parts[3])
    data, report = runs(), Path("report.html")
    if handler.path == "/download/pdf" and data:
        return send(handler, pdf_report(data[0]), "application/pdf", "scanforge-report.pdf")
    if handler.path == "/download/report" and report.exists():
        return send(handler, report.read_bytes(), "text/html", "scanforge-report.html")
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
