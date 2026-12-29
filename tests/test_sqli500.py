import unittest
from unittest.mock import patch

from scanforge import sqli

URL = "http://127.0.0.1/page?id=1"

class TestServerError(unittest.TestCase):
    def test_one_quote_crashes(self):
        fake = lambda url, opener: (500 if url.count("%27") == 1 else 200, False)
        with patch.object(sqli, "fetch", fake):
            self.assertEqual(len(sqli.check_sqli(URL, None)), 1)

    def test_always_crashing_page(self):
        with patch.object(sqli, "fetch", lambda url, opener: (500, False)):
            self.assertEqual(sqli.check_sqli(URL, None), [])

if __name__ == "__main__":
    unittest.main()
