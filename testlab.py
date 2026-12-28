from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

LINKS = '<a href="/">Home</a> <a href="/about">About</a> <a href="/login">Login</a> <a href="/search?q=test">Search</a> <a href="/safe?q=test">Safe</a> <a href="/files">Files</a>'

class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path)
        q = parse_qs(parts.query).get("q", [""])[0]
        text = ""
        if parts.path == "/search":
            text = q            # unsafe on purpose
        if parts.path == "/safe":
            text = escape(q)    # safe
        if parts.path == "/files":
            text = "<h1>Index of /files</h1>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if parts.path == "/login":
            self.send_header("Set-Cookie", "session=test123")
        self.end_headers()
        self.wfile.write(f"{LINKS}<p>{text}</p>".encode())

HTTPServer(("127.0.0.1", 8001), Page).serve_forever()
