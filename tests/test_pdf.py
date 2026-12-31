import unittest

from scanforge.pdf import build_pdf

class TestPdf(unittest.TestCase):
    def test_valid_start_and_end(self):
        data = build_pdf([("Hello (test)", 12, False)])
        self.assertTrue(data.startswith(b"%PDF"))
        self.assertTrue(data.endswith(b"%%EOF\n"))

if __name__ == "__main__":
    unittest.main()
