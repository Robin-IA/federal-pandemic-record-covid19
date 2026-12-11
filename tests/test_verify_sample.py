import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import verify_sample as v  # noqa: E402


class Judge(unittest.TestCase):
    def test_files_by_their_first_bytes(self):
        self.assertEqual(v.judge(200, "application/octet-stream", b"%PDF-1.7 ..."), "file")
        self.assertEqual(v.judge(200, "", b"PK\x03\x04 xlsx"), "file")
        self.assertEqual(v.judge(200, "application/pdf", b"\x00junk"), "file")

    def test_pages(self):
        page = b"<html><title>Executive Order on Protecting Worker Health</title>" + b"x" * 30000
        self.assertEqual(v.judge(200, "text/html", page), "issuance")
        self.assertEqual(v.judge(200, "text/html", b"<html><body>Moved</body></html>"), "small page")
        stub = b'<html><head><meta http-equiv="refresh" content="0; url=/new.html"></head></html>'
        self.assertEqual(v.judge(200, "text/html", stub), "redirect stub")
        shell = b"<html><title>Page Not Found | CDC</title>" + b"x" * 30000
        self.assertEqual(v.judge(200, "text/html", shell), "not found")

    def test_status(self):
        self.assertEqual(v.judge(404, "", b""), "not found")
        self.assertEqual(v.judge(503, "", b""), "error")

    def test_raw_mode_address(self):
        self.assertEqual(v.raw("https://web.archive.org/web/20200313234554/https://www.whitehouse.gov/x/"),
                         "https://web.archive.org/web/20200313234554id_/https://www.whitehouse.gov/x/")

    def test_sample_is_per_agency_and_repeatable(self):
        docs = [{"agency": a, "url": f"u{a}{i}"} for a in "AB" for i in range(20)] + [{"agency": "C", "url": "c"}]
        s1, s2 = v.sample(docs, 5, 3), v.sample(docs, 5, 3)
        self.assertEqual(s1, s2)
        self.assertEqual(sorted((a, sum(1 for d in s1 if d["agency"] == a)) for a in "ABC"), [("A", 5), ("B", 5), ("C", 1)])


if __name__ == "__main__":
    unittest.main()
