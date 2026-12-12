import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import extra_documents as ex

ROOT = Path(__file__).resolve().parents[1]


class Documents(unittest.TestCase):
    def test_committed_file(self):
        docs = ex.documents(ROOT / "build" / "extra-documents.tsv", lambda *a: [])
        self.assertTrue(docs)
        for d in docs:
            self.assertTrue(d["url"].startswith("https://web.archive.org/web/"))
            self.assertRegex(d["month"], r"^\d{4}-\d{2}$")
            self.assertTrue("2019-12" <= d["month"] <= "2023-05", d["title"])

    def test_versions_and_day(self):
        docs = ex.documents(ROOT / "build" / "extra-documents.tsv", lambda *a: [])
        kit = next(d for d in docs if d["title"].startswith("A Community Toolkit"))
        self.assertEqual(kit["langs"], ["Spanish"])
        self.assertIn("health-misinformation-toolkit-spanish.pdf", kit["tr"]["Spanish"])
        self.assertEqual(kit["day"], "2021-11-09")
        rfi = next(d for d in docs if d["title"].startswith("Call for Stories"))
        self.assertNotIn("day", rfi)


if __name__ == "__main__":
    unittest.main()
