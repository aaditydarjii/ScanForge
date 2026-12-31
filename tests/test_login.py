import unittest

from scanforge.login import build_cookie, find_login, login

class TestLogin(unittest.TestCase):
    def test_finds_login_form(self):
        html = '<form><input name="u"><input type="password" name="p"></form>'
        self.assertEqual(find_login(html)["user"], "u")

    def test_outside_site_refused(self):
        with self.assertRaises(ValueError):
            login("http://example.com/login", "a", "b")

    def test_no_login_keeps_cookie(self):
        self.assertEqual(build_cookie({"cookie": ["a=1"]}, "http://127.0.0.1/"), "a=1")

    def test_other_port_refused(self):
        with self.assertRaises(ValueError):
            build_cookie({"login_url": ["http://127.0.0.1:9/x"]}, "http://127.0.0.1:8/")

if __name__ == "__main__":
    unittest.main()
