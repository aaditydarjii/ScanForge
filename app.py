from scanforge.login import build_cookie
from scanforge.download import download
from scanforge.pages import add_menu, render
from scanforge.ui import STYLE
import secrets
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from scanforge.scanner import scan

TOKEN = secrets.token_hex(16)

def home(message=""):
    return f"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ScanForge</title>{STYLE}
<main>
<h1>ScanForge</h1>
<div class="line"></div>
<p>Find common web security issues, with evidence and fixes.</p>
<form method="post" class="box">
<input type="hidden" name="token" value="{TOKEN}">
<input name="url" value="http://127.0.0.1:8001" aria-label="Target URL">
<input name="cookie" placeholder="Session cookie (optional)">
<details style="margin-bottom:12px"><summary>Log in first (optional)</summary>
<input name="login_url" placeholder="Login page URL">
<input name="username" placeholder="Username">
<input name="password" type="password" placeholder="Password"></details>
<label><input type="checkbox" name="permit" required> I have permission to scan this</label>
<button>Start scan</button>
</form>
<p><b>{escape(message)}</b></p>
<small>Local targets only: 127.0.0.1 and localhost.</small>
</main>"""

class App(BaseHTTPRequestHandler):
    def send(self, page):
        page = add_menu(page)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_GET(self):
        if self.headers.get("Host") != "127.0.0.1:5050":
            return self.send_error(403)
        if self.path.startswith("/download"):
            return download(self)
        self.send(render(self.path) or home())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode())
        if form.get("token", [""])[0] != TOKEN:
            return self.send_error(403)
        try:
            if "permit" not in form:
                raise ValueError("Tick the permission box first")
            target = form.get("url", [""])[0].strip()
            page = scan(target, cookie=build_cookie(form, target))
            page = page.replace("<h1>", '<a class="btn top" href="/">Scan again</a><h1>', 1).replace("</main>", '<div class="actions"><a class="btn" href="/download/report">Download report</a> <a class="btn" href="/download/csv">Download CSV</a> <a class="btn" href="/download/pdf">Download PDF</a> <a class="btn" href="/">Scan again</a></div></main>')
        except Exception as error:
            page = home(f"Scan failed: {error}")
        self.send(page)

print("Open http://127.0.0.1:5050")
HTTPServer(("127.0.0.1", 5050), App).serve_forever()
