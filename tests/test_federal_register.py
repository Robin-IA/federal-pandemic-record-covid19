import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import federal_register as fr  # noqa: E402


class Agency(unittest.TestCase):
    def test_sub_agency_the_explorer_has(self):
        self.assertEqual(fr.agency(["Health and Human Services Department", "Centers for Disease Control and Prevention"], "2020-09-04"), "CDC")

    def test_new_agency_by_its_own_name(self):
        self.assertEqual(fr.agency(["Nuclear Regulatory Commission"], "2020-07-13"), "NRC")
        self.assertEqual(fr.agency(["Commerce Department", "Patent and Trademark Office"], "2020-05-01"), "USPTO")
        self.assertEqual(fr.agency(["Inter-American Foundation"], "2020-05-01"), "Inter-American Foundation")

    def test_unlisted_sub_agency_folds_into_listed_department(self):
        self.assertEqual(fr.agency(["Agriculture Department", "Farm Service Agency"], "2020-05-01"), "USDA")
        self.assertEqual(fr.agency(["Transportation Department", "Federal Aviation Administration"], "2020-05-01"), "FAA")

    def test_office_of_the_secretary_goes_to_department(self):
        self.assertEqual(fr.agency(["Health and Human Services Department", "Office of the Secretary"], "2020-05-01"), "HHS")

    def test_president_by_date(self):
        self.assertEqual(fr.agency(["Executive Office of the President"], "2021-01-06"), "White House (Trump)")
        self.assertEqual(fr.agency(["Executive Office of the President"], "2021-01-26"), "White House (Biden)")


class Kind(unittest.TestCase):
    def test_types(self):
        self.assertEqual(fr.kind("Notice", ""), "Federal Register notice")
        self.assertEqual(fr.kind("Rule", ""), "Federal Register rule")
        self.assertEqual(fr.kind("Presidential Document", "Executive Order"), "Executive order (Federal Register)")


class Keep(unittest.TestCase):
    def test_keep(self):
        self.assertTrue(fr.keep("Temporary Halt in Residential Evictions To Prevent the Further Spread of COVID-19"))
        self.assertFalse(fr.keep("Agency Information Collection Activities: COVID-19 Provider Relief Fund"))
        self.assertFalse(fr.keep("Fees for Sanitation Inspections of Cruise Ships"))


class Documents(unittest.TestCase):
    def test_notices_are_not_charted(self):
        api = [{"title": "Temporary Halt in Residential Evictions To Prevent the Further Spread of COVID-19",
                "type": "Notice", "subtype": None, "publication_date": "2020-09-04", "document_number": "2020-19654",
                "pdf_url": "https://www.govinfo.gov/content/pkg/FR-2020-09-04/pdf/2020-19654.pdf",
                "agencies": [{"name": "Health and Human Services Department"}, {"name": "Centers for Disease Control and Prevention"}]},
               {"title": "Occupational Exposure to COVID-19; Emergency Temporary Standard", "type": "Rule",
                "subtype": None, "publication_date": "2021-06-21", "document_number": "2021-12428",
                "pdf_url": "https://www.govinfo.gov/content/pkg/FR-2021-06-21/pdf/2021-12428.pdf",
                "agencies": [{"name": "Labor Department"}, {"name": "Occupational Safety and Health Administration"}]}]
        caps = {"FR-2020-09-04/pdf/2020-19654.pdf": ["20200904120000", "https://www.govinfo.gov/content/pkg/FR-2020-09-04/pdf/2020-19654.pdf"],
                "FR-2021-06-21/pdf/2021-12428.pdf": None}
        tsv = "\t".join(fr.HEADER) + "\n" + "\n".join("\t".join(r) for r in fr.rows(api, caps)) + "\n"
        p = Path(self.id() + ".tsv")
        try:
            p.write_text(tsv, encoding="utf-8")
            docs = fr.documents(p, lambda *a: [])
        finally:
            p.unlink()
        self.assertEqual(len(docs), 1)  # the rule has no capture
        d = docs[0]
        self.assertEqual((d["agency"], d["type"], d["day"], d["nc"]), ("CDC", "Federal Register notice", "2020-09-04", 1))
        self.assertTrue(d["url"].startswith("https://web.archive.org/web/20200904120000/https://www.govinfo.gov/"))


if __name__ == "__main__":
    unittest.main()
