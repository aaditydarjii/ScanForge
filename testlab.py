from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

PAGES = ["/", "/about", "/login", "/search?q=test", "/safe?q=test", "/files", "/item?id=1", "/contact", "/go?next=/about"]
LINKS = " ".join(f'<a href="{p}">{p}</a>' for p in PAGES)

class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path)
        if parts.path == "/go":  # unsafe on purpose
            self.send_response(302)
            self.send_header("Location", parse_qs(parts.query).get("next", ["/"])[0])
            self.end_headers()
            return
        query = parse_qs(parts.query)
        q = query.get("q", [""])[0]
        text = ""
        if parts.path == "/search":
            text = q  # unsafe on purpose
        if parts.path == "/safe":
            text = escape(q)
        if parts.path == "/files":
            text = "<h1>Index of /files</h1>"
        if parts.path == "/item" and "'" in query.get("id", [""])[0]:
            text = "You have an error in your SQL syntax"  # fake error
        if parts.path == "/contact":
            text = '<form action="/result"><input name="name"></form>'
        if parts.path == "/result":
            text = query.get("name", [""])[0]  # unsafe on purpose
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if parts.path == "/login":
            self.send_header("Set-Cookie", "session=test123")
        self.end_headers()
        self.wfile.write(f"{LINKS}<p>{text}</p>".encode())

HTTPServer(("127.0.0.1", 8001), Page).serve_forever()
