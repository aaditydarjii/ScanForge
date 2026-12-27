from http.server import BaseHTTPRequestHandler, HTTPServer

class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        if self.path == "/login":
            self.send_header("Set-Cookie", "session=test123; HttpOnly; Secure; SameSite=Lax; HttpOnly; Secure; SameSite=Lax")
        self.end_headers()
        self.wfile.write(b'<a href="/">Home</a> <a href="/about">About</a> <a href="/login">Login</a>')

HTTPServer(("127.0.0.1", 8001), Page).serve_forever()
