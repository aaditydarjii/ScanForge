import unittest
from email.message import Message

from scanforge.redirect import MARKER, check_redirect

class FakeSite:
    def __init__(self, location):
        self.location = location

    def open(self, url, timeout=None):
        response = type("Response", (), {})()
        response.status = 302
        response.headers = Message()
        response.headers["Location"] = self.location
        return response

URL = "http://127.0.0.1/go?next=/about"

class TestRedirect(unittest.TestCase):
    def test_open_redirect(self):
        self.assertEqual(len(check_redirect(URL, FakeSite(MARKER))), 1)

    def test_safe_redirect(self):
        self.assertEqual(check_redirect(URL, FakeSite("/about")), [])

if __name__ == "__main__":
    unittest.main()
