import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import classify  # noqa: E402


def k(title, key="example.gov/files/doc.pdf", agency="CDC", fmt="PDF"):
    return classify.kind(title, key, agency, fmt)


class Kinds(unittest.TestCase):
    def test_titles_name_their_kind(self):
        cases = {
            "Coronavirus Disease 2019 (COVID-19) Fact Sheet": "Fact sheet",
            "Paycheck Protection Program Frequently Asked Questions": "FAQ",
            "Comprehensive Hospital Preparedness Checklist for Coronavirus Disease": "Checklist",
            "Stop the Spread of Germs poster": "Poster, flyer or graphic",
            "K-12 Schools COVID-19 Mitigation Toolkit": "Toolkit",
            "COVID-19 Surveillance Webinar": "Presentation",
            "Dear Tribal Leader Letter on Nov. 18 Consultation": "Letter",
            "Loan Forgiveness Application Form": "Form or template",
            "Interim Infection Prevention and Control Recommendations": "Guidance",
            "Consolidated forecasts incident cumulative deaths 2020 12 14": "Data",
            "Lake County, Illinois Recovery Plan": "Plan or strategy",
            "Medicare COVID-19 Lessons Learned Report": "Report",
            "Decision Memorandum": "Memo or bulletin",
            "Notice 2020-15": "Order, rule or notice",
            "COVID-19 Case Investigation Scenarios": "Training or exercise",
            "Transcript: what your test results mean video": "Transcript",
            "Key Times to Wear a Mask": "Guidance",
        }
        for title, want in cases.items():
            self.assertEqual(k(title), want, title)

    def test_the_narrower_kind_wins(self):
        self.assertEqual(k("FAQ about the interim guidance"), "FAQ")
        self.assertEqual(k("Guidance checklist for schools"), "Checklist")
        self.assertEqual(k("Fact sheet for patients on the emergency use authorization"), "Fact sheet")

    def test_the_file_name_counts_when_the_title_does_not_say(self):
        self.assertEqual(k("Covid19 symptoms", "cdc.gov/downloads/COVID19-symptoms-poster-11x17.pdf"),
                         "Poster, flyer or graphic")
        self.assertEqual(k("Term Sheet", "home.treasury.gov/system/files/136/HAFP-0066-NewYork-TermSheets.pdf",
                           "Treasury"), "Agreement or terms")

    def test_word_parts_do_not_match(self):
        # "eua" is Portuguese for "USA", not an emergency use authorization.
        self.assertEqual(k("Possíveis itens a serem incluídos em um kit fora dos EUA",
                           "cdc.gov/d/inside-the-home-kit-portuguese.pdf"), "Other document")
        self.assertNotEqual(k("Reformatted guidance", "cdc.gov/d/reformatted.pdf"), "Form or template")

    def test_agencies(self):
        self.assertEqual(k("GAO-21-365 Highlights, DECENNIAL CENSUS: Bureau survey data", agency="GAO"), "Report")
        self.assertEqual(k("Section 104", "files.covid19treatmentguidelines.nih.gov/guidelines/section/section_104.pdf",
                           agency="NIH"), "Guidance")
        self.assertEqual(k("Svh public posting release 11 03 22", agency="VA", fmt="Excel"), "Data")
        self.assertEqual(k("Eight Core Goals"), "Other document")


class Topics(unittest.TestCase):
    def test_a_document_can_have_several_topics_or_none(self):
        self.assertEqual(classify.topics("Testing and masks in K-12 schools", "cdc.gov/d/k12.pdf"),
                         ["Masks", "Testing", "Schools and child care"])
        self.assertEqual(classify.topics("Eight Core Goals", "cdc.gov/d/COVID19DMI.pdf"), [])

    def test_topics_read_the_file_name_too(self):
        self.assertEqual(classify.topics("Covid19 symptoms", "cdc.gov/d/COVID19-symptoms-vaccine-ship.pdf"),
                         ["Vaccines", "Travel", "Staying well at home"])

    def test_word_parts_do_not_match(self):
        # "immigrants" holds "grants"; "contest" holds "test".
        self.assertEqual(classify.topics("Outreach to refugees and immigrants", "cdc.gov/d/outreach.pdf"), [])
        self.assertEqual(classify.topics("Poster contest winners", "cdc.gov/d/contest.pdf"), [])

    def test_agency_and_site_topics(self):
        self.assertEqual(classify.topics("Transaction Summary", "home.treasury.gov/system/files/x.pdf", "Treasury"),
                         ["Relief money"])
        self.assertEqual(classify.topics("Section 104", "files.covid19treatmentguidelines.nih.gov/guidelines/section_104.pdf",
                                         "NIH"), ["Treatment"])


if __name__ == "__main__":
    unittest.main()
