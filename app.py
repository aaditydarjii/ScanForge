import secrets
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from checks import check_headers, check_cookies, check_server
from report import save_report

TOKEN = secrets.token_hex(16)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def scan(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or parts.hostname not in ("127.0.0.1", "localhost"):
        raise ValueError("Only your own computer (127.0.0.1 or localhost) is allowed for now")
    try:
        response = build_opener(NoRedirect).open(url, timeout=5)
    except HTTPError as error:
        response = error
    findings = []
    for check in [check_headers, check_cookies, check_server]:
        findings += check(response.headers)
    return save_report(url, response.status, findings).read_text(encoding="utf-8")

def home(message=""):
    return f"""<!doctype html><meta charset="utf-8"><title>ScanForge</title>
<body style="background:#111827;color:#f3f4f6;font-family:sans-serif;padding:30px">
<h1>ScanForge</h1>
<form method="post">
<input type="hidden" name="token" value="{TOKEN}">
<input name="url" size="40" value="http://127.0.0.1:8001">
<button>Scan</button>
</form>
<p>{escape(message)}</p>"""

class App(BaseHTTPRequestHandler):
    def send(self, page):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_GET(self):
        if self.headers.get("Host") != "127.0.0.1:5050":
            return self.send_error(403)
        self.send(home())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode())
        if form.get("token", [""])[0] != TOKEN:
            return self.send_error(403)
        try:
            page = scan(form.get("url", [""])[0].strip())
            page += '<p><a style="color:#60a5fa" href="/">Scan again</a></p>'
        except Exception as error:
            page = home(f"Scan failed: {error}")
        self.send(page)

print("Open http://127.0.0.1:5050")
HTTPServer(("127.0.0.1", 5050), App).serve_forever()
