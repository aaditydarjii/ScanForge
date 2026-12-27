from http.server import BaseHTTPRequestHandler, HTTPServer

class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Set-Cookie", "session=test123; HttpOnly; Secure; SameSite=Lax")
        self.end_headers()
        self.wfile.write(b"Test page")

HTTPServer(("127.0.0.1", 8001), Page).serve_forever()
