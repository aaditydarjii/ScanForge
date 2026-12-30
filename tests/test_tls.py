import ssl
import time
import unittest
from unittest.mock import patch

from scanforge import tls

class TestCertificate(unittest.TestCase):
    def test_http_is_skipped(self):
        self.assertEqual(tls.check_certificate("http://127.0.0.1"), [])

    def test_untrusted_certificate(self):
        with patch.object(tls, "fetch_expiry", side_effect=ssl.SSLCertVerificationError()):
            self.assertEqual(len(tls.check_certificate("https://127.0.0.1")), 1)

    def test_good_certificate(self):
        with patch.object(tls, "fetch_expiry", return_value=time.time() + 90 * 86400):
            self.assertEqual(tls.check_certificate("https://127.0.0.1"), [])

if __name__ == "__main__":
    unittest.main()
