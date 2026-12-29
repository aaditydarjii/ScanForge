import unittest
from email.message import Message

from scanforge.checks import check_cookies, check_headers, check_server
from scanforge.listing import check_listing

def headers(name=None, value=None):
    message = Message()
    if name:
        message[name] = value
    return message

class TestChecks(unittest.TestCase):
    def test_all_headers_missing(self):
        self.assertEqual(len(check_headers(headers())), 4)

    def test_weak_cookie(self):
        self.assertEqual(len(check_cookies(headers("Set-Cookie", "id=1"))), 3)

    def test_safe_cookie(self):
        safe = "id=1; HttpOnly; Secure; SameSite=Lax"
        self.assertEqual(check_cookies(headers("Set-Cookie", safe)), [])

    def test_server_version(self):
        self.assertEqual(len(check_server(headers("Server", "nginx/1.2"))), 1)

    def test_directory_listing(self):
        self.assertTrue(check_listing("<h1>Index of /files</h1>"))

if __name__ == "__main__":
    unittest.main()
