import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "build"))
import build_site  # noqa: E402
import harvest  # noqa: E402
import languages  # noqa: E402


def phe(source, key, ts):
    host = "https://www.phe.gov/emergency/news/healthactions/phe/Pages/" if source == "phe" \
        else "https://aspr.hhs.gov/legal/PHE/Pages/"
    slug = key.rsplit("/", 1)[-1]
    return {"source": source, "agency": "HHS (ASPR)", "key": key, "languages": [],
            "timestamp": ts, "original": host + slug}


def keep(*records):
    docs = [e for e in (build_site.entry(r, {}) for r in records) if e]
    return build_site.one_per_declaration(docs)


class PublicHealthEmergency(unittest.TestCase):
    def test_declarations_and_renewals_count(self):
        for slug in ["2019-ncov.aspx", "covid19-21apr2020.aspx", "covdi-15oct21.aspx",
                     "covid19-14jan2022.aspx", "covid19-9feb2023.aspx"]:
            self.assertTrue(build_site.PHE_COVID.search("/pages/" + slug), slug)

    def test_other_pages_in_the_folder_do_not(self):
        for slug in ["letter-to-governors-on-the-covid-19-response.aspx", "mers-cov.aspx",
                     "opioids-7jan2021.aspx", "allitems.aspx"]:
            self.assertFalse(build_site.PHE_COVID.search("/pages/" + slug), slug)

    def test_opioid_renewal_named_like_covid_is_left_out(self):
        self.assertEqual(keep(phe("phe", "phe.gov/x/pages/covid19-7april2021.aspx", "20210407193309")), [])

    def test_renewal_titles_take_the_date_from_the_address(self):
        (d,) = keep(phe("phe-aspr", "aspr.hhs.gov/legal/phe/pages/covid19-11jan23.aspx", "20230111151419"))
        self.assertEqual(d["title"], "Renewal of the COVID-19 public health emergency, 11 Jan 2023")
        self.assertEqual(d["month"], "2023-01")

    def test_rehosted_copy_counts_once_from_the_first_capture(self):
        docs = keep(phe("phe-aspr", "aspr.hhs.gov/legal/phe/pages/covid-15oct21.aspx", "20220716093430"),
                    phe("phe", "phe.gov/x/pages/covdi-15oct21.aspx", "20211015183027"))
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0]["month"], "2021-10")
        self.assertIn("phe.gov", docs[0]["url"])

    def test_other_documents_are_untouched(self):
        a = {"type": "PDF", "title": "Same", "url": "u1", "month": "2020-01"}
        b = dict(a, url="u2")
        self.assertEqual(build_site.one_per_declaration([a, b]), [a, b])


def hub_doc(key, **kw):
    return {"source": "fda", "agency": "FDA", "key": key, "languages": [], "mimetype": "application/pdf",
            "timestamp": "20201219000000", "first_ts": "20201219000000",
            "original": "https://www." + key} | kw


class HubTitles(unittest.TestCase):
    def test_link_text_is_the_title(self):
        d = build_site.entry(hub_doc("fda.gov/media/144638/download", link_text="Moderna EUA letter"), {})
        self.assertEqual(d["title"], "Moderna EUA letter")

    def test_without_link_text_the_file_name_is_the_title(self):
        d = build_site.entry(hub_doc("osha.gov/sites/default/files/publications/osha4017.pdf"), {})
        self.assertEqual(d["title"], "Osha4017")

    def test_a_language_name_alone_is_not_a_title(self):
        for text in ["French Creole", "Spanish", "Chinese (Simplified)", "Haitian Creole version"]:
            d = build_site.entry(hub_doc("osha.gov/x/osha4007.pdf", link_text=text), {})
            self.assertEqual(d["title"], "Osha4007", text)

    def test_an_address_is_not_a_title(self):
        d = build_site.entry(hub_doc("aphis.usda.gov/import/covid-19-info.pdf",
                                     link_text="www.aphis.usda.gov/import/covid-19-info.pdf"), {})
        self.assertEqual(d["title"], "Covid 19 info")

    def test_untitled_fda_media_is_named_by_its_id(self):
        d = build_site.entry(hub_doc("fda.gov/media/142399/download"), {})
        self.assertEqual(d["title"], "FDA document 142399")

    def test_a_file_in_two_sources_is_listed_once_earliest_first(self):
        a = hub_doc("home.treasury.gov/system/files/136/plan.pdf", source="treasury",
                    first_ts="20210501000000", link_text="Plan")
        b = hub_doc("home.treasury.gov/system/files/136/plan.pdf", source="treasury-cares",
                    first_ts="20200601000000", link_text="Plan")
        c = hub_doc("home.treasury.gov/system/files/136/other.pdf")
        kept, repeats = build_site.one_per_file([a, b, c])
        self.assertEqual((kept, repeats), ([b, c], 1))

    def test_a_title_in_another_language_is_kept(self):
        d = build_site.entry(hub_doc("dol.gov/whd/pandemic/1422-spanish.pdf",
                                     link_text="Derechos del empleado sobre licencia laboral pagada"), {})
        self.assertEqual(d["title"], "Derechos del empleado sobre licencia laboral pagada")


def upload(path, ts="20210301000000"):
    key = "trumpwhitehouse.archives.gov/wp-content/uploads/" + path
    return {"source": "wh-uploads-trump", "agency": "White House (Trump)", "key": key, "languages": [],
            "timestamp": ts, "first_ts": ts, "mimetype": "application/pdf", "original": "https://" + key}


class WhiteHouseUploads(unittest.TestCase):
    def test_dated_by_the_upload_month_not_the_mirror_capture(self):
        d = build_site.entry(upload("2020/04/Guidelines-for-Opening-Up-America-Again.pdf"), {})
        self.assertEqual(d["month"], "2020-04")
        self.assertIn("/web/20210301000000/", d["url"])

    def test_uploads_outside_the_period_are_left_out(self):
        self.assertIsNone(build_site.entry(upload("2019/09/Vaccine-Order.pdf"), {}))
        self.assertIsNone(build_site.entry(upload("2023/06/Wind-Down.pdf"), {}))


if __name__ == "__main__":
    unittest.main()


class Translations(unittest.TestCase):
    def folded(self, *names, members=True):
        recs = [{"source": "cdc-dl", "agency": "CDC", "key": "cdc.gov/d/" + n, "url_day": None,
                 "original": "https://www.cdc.gov/d/" + n, "timestamp": ts, "mimetype": "application/pdf"}
                for n, ts in names]
        d = languages.fold(recs)[0]
        if not members:
            for m in d["members"]:
                m.pop("original")
        return build_site.entry(d, {})

    def test_each_language_links_its_own_file(self):
        d = self.folded(("guide.pdf", "20200401000000"), ("guide-sp.pdf", "20200501000000"),
                        ("guide-ko_hr_korean.pdf", "20200601000000"))
        self.assertEqual(d["langs"], ["Korean", "Spanish"])
        self.assertEqual(d["tr"], {
            "Spanish": "https://web.archive.org/web/20200501000000/https://www.cdc.gov/d/guide-sp.pdf",
            "Korean": "https://web.archive.org/web/20200601000000/https://www.cdc.gov/d/guide-ko_hr_korean.pdf"})

    def test_a_document_only_in_translation_links_its_own_file_too(self):
        d = self.folded(("guide-arabic.pdf", "20200501000000"))
        self.assertEqual(d["tr"], {"Arabic": d["url"]})

    def test_english_only_documents_carry_no_links(self):
        self.assertNotIn("tr", self.folded(("guide.pdf", "20200401000000")))

    def test_older_documents_without_addresses_carry_no_links(self):
        d = self.folded(("guide.pdf", "20200401000000"), ("guide-sp.pdf", "20200501000000"), members=False)
        self.assertNotIn("tr", d)


def briefing_room(source, path, ts="20250115000000"):
    url = "https://bidenwhitehouse.archives.gov/briefing-room/" + path
    return {"source": source, "agency": "White House (Biden)", "key": url[8:].rstrip("/"), "languages": [],
            "timestamp": ts, "original": url, "url_day": harvest.url_day(url), "mimetype": "text/html"}


class BidenBriefingRoom(unittest.TestCase):
    def test_dated_by_the_day_in_the_address_not_the_mirror_capture(self):
        d = build_site.entry(briefing_room("whb-briefings", "press-briefings/2021/01/27/"
                                           "press-briefing-by-white-house-covid-19-response-team-and-public-health-officials/"), {})
        self.assertEqual((d["month"], d["day"], d["type"]), ("2021-01", "2021-01-27", "Press briefing"))
        self.assertTrue(d["url"].startswith("https://web.archive.org/web/20250115000000/"))

    def test_type_comes_from_the_slug_then_the_section(self):
        cases = {("whb-statements", "statements-releases/2021/12/02/fact-sheet-president-bidens-new-actions-to-protect-americans-from-covid-19-this-winter/"): "Fact sheet",
                 ("whb-statements", "statements-releases/2021/08/23/statement-by-president-joe-biden-on-the-fda-approval-of-the-pfizer-vaccine/"): "Statement",
                 ("whb-statements", "statements-releases/2021/02/11/readout-of-the-white-house-covid-19-response-teams-call-with-governors/"): "Readout",
                 ("whb-remarks", "speeches-remarks/2021/09/09/remarks-by-president-biden-on-fighting-the-covid-19-pandemic-3/"): "Remarks",
                 ("whb-legislation", "legislation/2021/03/11/bill-signing-h-r-1319/"): "Legislation"}
        for (source, path), want in cases.items():
            self.assertEqual(build_site.entry(briefing_room(source, path), {})["type"], want, path)

    def test_wordpress_repeat_numbers_drop_and_repeats_take_the_date(self):
        docs = [build_site.entry(briefing_room("whb-briefings", f"press-briefings/2021/03/0{d}/"
                                               f"press-briefing-by-white-house-covid-19-response-team-and-public-health-officials{s}/"), {})
                for d, s in [(1, "-9"), (3, "-10")]]
        self.assertEqual({d["title"] for d in docs},
                         {"Press briefing by white house covid 19 response team and public health officials"})
        titles = [d["title"] for d in build_site.one_title_each(docs)]
        self.assertEqual(titles, ["Press briefing by white house covid 19 response team and public health officials, March 1, 2021",
                                  "Press briefing by white house covid 19 response team and public health officials, March 3, 2021"])

    def test_a_number_that_belongs_to_the_title_stays(self):
        d = build_site.entry(briefing_room("whb-remarks", "speeches-remarks/2021/03/11/remarks-on-covid-19-and-hr-1319/"), {})
        self.assertTrue(d["title"].endswith("1319"))
        d = build_site.entry(briefing_room("whb-statements", "statements-releases/2021/07/01/statement-on-the-fight-against-covid-19/"), {})
        self.assertTrue(d["title"].endswith("covid 19"), d["title"])

    def test_after_the_emergency_ends_is_left_out(self):
        self.assertIsNone(build_site.entry(briefing_room("whb-briefings", "press-briefings/2023/05/12/covid-wind-down/"), {}))


class FileKinds(unittest.TestCase):
    def test_a_file_gets_a_kind_and_keeps_its_format(self):
        d = build_site.entry(hub_doc("osha.gov/publications/osha4017.pdf", link_text="Worker Exposure Risk Poster"), {})
        self.assertEqual((d["type"], d["fmt"]), ("Poster, flyer or graphic", "PDF"))


class Excluded(unittest.TestCase):
    def test_the_tsv_loads_and_names_its_reasons(self):
        ex = build_site.load_excluded(Path(__file__).resolve().parents[1] / "build" / "exclude.tsv")
        self.assertIn("trumpwhitehouse.archives.gov/wp-content/uploads/2019/12/budgetary-impact-analysis-for-executive-order-"
                      "13829-entitled-task-force-on-the-united-states-postal-system.pdf", ex)
        self.assertTrue(all(ex.values()), "every line needs a reason")

    def test_keys_are_canonical(self):
        ex = build_site.load_excluded(Path(__file__).resolve().parents[1] / "build" / "exclude.tsv")
        for key in ex:
            self.assertEqual(key, harvest.canonical("https://" + key), key)

    def test_excluded_documents_drop_and_unmatched_keys_are_reported(self):
        docs = [{"key": "a.gov/x.pdf"}, {"key": "a.gov/y.pdf"}]
        kept, n, unmatched = build_site.drop_excluded(docs, {"a.gov/y.pdf": "not COVID", "a.gov/z.pdf": "later source"})
        self.assertEqual((kept, n, unmatched), ([{"key": "a.gov/x.pdf"}], 1, ["a.gov/z.pdf"]))


class IssuanceKinds(unittest.TestCase):
    def test_issuances_keep_their_own_types(self):
        d = build_site.entry(briefing_room("whb-statements",
                                           "statements-releases/2021/08/23/statement-by-president-joe-biden-on-the-fda-approval/"), {})
        self.assertEqual(d["type"], "Statement")
        self.assertNotIn("fmt", d)


class CarriedOver(unittest.TestCase):
    def up(self, host, path, source):
        return {"source": source, "agency": "White House (Biden)" if "biden" in host else "White House (Trump)",
                "key": f"{host}/wp-content/uploads/{path}"}

    def test_2020_biden_site_uploads_are_dropped_or_relabelled(self):
        docs = [self.up("trumpwhitehouse.archives.gov", "2020/02/Letter.pdf", "wh-uploads-trump"),
                self.up("bidenwhitehouse.archives.gov", "2020/02/Letter.pdf", "wh-uploads-biden"),
                self.up("bidenwhitehouse.archives.gov", "2020/03/Only-here.pdf", "wh-uploads-biden"),
                self.up("bidenwhitehouse.archives.gov", "2021/03/ARP.pdf", "wh-uploads-biden")]
        kept, dropped = build_site.carried_over(docs)
        self.assertEqual(dropped, 1)
        self.assertEqual([(d["key"].split("/")[0], d["agency"]) for d in kept],
                         [("trumpwhitehouse.archives.gov", "White House (Trump)"),
                          ("bidenwhitehouse.archives.gov", "White House (Trump)"),
                          ("bidenwhitehouse.archives.gov", "White House (Biden)")])


class Mmwr(unittest.TestCase):
    def test_reports_become_dated_cdc_documents_with_topics(self):
        import tempfile
        rows = ("# comment\nkey\tpublished\ttimestamp\toriginal\ttitle\n"
                "cdc.gov/mmwr/volumes/69/wr/mm6912e2.htm\t2020-03-27\t20200327000000\t"
                "https://www.cdc.gov/mmwr/volumes/69/wr/mm6912e2.htm\tSevere Outcomes Among Patients with COVID-19 in Nursing Homes\n"
                "cdc.gov/mmwr/volumes/72/wr/mm7230a1.htm\t2023-07-28\t20230728000000\t"
                "https://www.cdc.gov/mmwr/volumes/72/wr/mm7230a1.htm\tAfter the period\n")
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False) as f:
            f.write(rows)
        docs = build_site.mmwr_reports(Path(f.name))
        self.assertEqual(len(docs), 1)
        d = docs[0]
        self.assertEqual((d["agency"], d["type"], d["month"], d["day"]), ("CDC", "MMWR report", "2020-03", "2020-03-27"))
        self.assertEqual(d["url"], "https://web.archive.org/web/20200327000000/https://www.cdc.gov/mmwr/volumes/69/wr/mm6912e2.htm")
        self.assertIn("Health care", d["topics"])

    def test_no_file_no_reports(self):
        self.assertEqual(build_site.mmwr_reports(Path("/nonexistent.tsv")), [])
