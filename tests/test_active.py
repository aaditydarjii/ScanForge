import unittest
from email.message import Message
from html import escape
from urllib.parse import unquote_plus

from scanforge.forms import form_links
from scanforge.scanner import LinkFinder, make_opener, scan
from scanforge.sqli import check_sqli
from scanforge.xss import check_xss

class FakeSite:
    def __init__(self, page):
        self.page = page

    def open(self, url, timeout=None):
        body = self.page(url).encode()
        response = type("Response", (), {})()
        response.headers = Message()
        response.headers["Content-Type"] = "text/html"
        response.read = lambda limit=None: body
        response.geturl = lambda: url
        return response

URL = "http://127.0.0.1:8001/page?q=test"

class TestActive(unittest.TestCase):
    def test_xss_unsafe_page(self):
        self.assertEqual(len(check_xss(URL, FakeSite(unquote_plus))), 1)

    def test_xss_safe_page(self):
        site = FakeSite(lambda url: escape(unquote_plus(url)))
        self.assertEqual(check_xss(URL, site), [])

    def test_sqli_error(self):
        site = FakeSite(lambda url: "error in your SQL syntax" if "%27" in url else "ok")
        self.assertEqual(len(check_sqli(URL, site)), 1)

    def test_sqli_clean(self):
        self.assertEqual(check_sqli(URL, FakeSite(lambda url: "ok")), [])

    def test_get_form(self):
        html = '<form action="/r"><input name="n"></form>'
        self.assertEqual(form_links(html), ["/r?n=test"])

    def test_post_form_skipped(self):
        html = '<form method="post"><input name="n"></form>'
        self.assertEqual(form_links(html), [])

    def test_password_form_skipped(self):
        html = '<form><input type="password" name="p"></form>'
        self.assertEqual(form_links(html), [])

    def test_cookie_opener(self):
        self.assertIn(("Cookie", "a=b"), make_opener("a=b").addheaders)

    def test_link_found(self):
        finder = LinkFinder()
        finder.feed('<a href="/about">About</a>')
        self.assertEqual(finder.links, ["/about"])

    def test_outside_site_blocked(self):
        with self.assertRaises(ValueError):
            scan("http://example.com")

if __name__ == "__main__":
    unittest.main()
