"""Federal Register COVID-19 documents (#38).

The list comes from the FederalRegister.gov API: documents published from
1 January 2020 to 11 May 2023 whose text mentions COVID-19, coronavirus or
SARS-CoV-2 and whose title names COVID-19, coronavirus, SARS-CoV-2 or the
pandemic, less paperwork, meeting, advisory-committee and grant-competition
notices. Each links to the first Wayback capture of its official PDF on
govinfo.gov. build/federal-register.tsv holds the result (made 12 December
2026, with the Wayback lookup run from a browser); `documents()` reads that
committed file, so a rebuild needs neither the API nor the Wayback Machine.

Agency notices are listed with the other documents but are not counted in the
overview chart (the app skips entries marked "nc").
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

TITLE = re.compile(r"covid|coronavirus|sars-cov|pandemic", re.IGNORECASE)
DROP = re.compile(r"information collection|paperwork|meeting|special emphasis panel|applications for new awards"
                  r"|advisory committee|correction$|sunshine act|privacy act of 1974"
                  r"|request for (information|comment)s?$|^submission for omb", re.IGNORECASE)

# FederalRegister.gov agency name -> the explorer's name. Agencies the explorer
# already has keep its names; the rest go by a short form of their own name.
AGENCIES = {
    "Centers for Disease Control and Prevention": "CDC",
    "Centers for Medicare & Medicaid Services": "CMS",
    "Food and Drug Administration": "FDA",
    "National Institutes of Health": "NIH",
    "Occupational Safety and Health Administration": "OSHA",
    "Federal Emergency Management Agency": "FEMA",
    "Internal Revenue Service": "IRS",
    "Health and Human Services Department": "HHS",
    "Education Department": "ED",
    "Veterans Affairs Department": "VA",
    "Treasury Department": "Treasury",
    "Agriculture Department": "USDA",
    "Labor Department": "DOL",
    "Homeland Security Department": "DHS",
    "Small Business Administration": "SBA",
    "Transportation Department": "DOT",
    "Federal Aviation Administration": "FAA",
    "Federal Transit Administration": "FTA",
    "Commerce Department": "Commerce",
    "Patent and Trademark Office": "USPTO",
    "National Oceanic and Atmospheric Administration": "NOAA",
    "Defense Department": "DOD",
    "Justice Department": "DOJ",
    "State Department": "State",
    "Energy Department": "DOE",
    "Federal Energy Regulatory Commission": "FERC",
    "Housing and Urban Development Department": "HUD",
    "Nuclear Regulatory Commission": "NRC",
    "Consumer Financial Protection Bureau": "CFPB",
    "Federal Communications Commission": "FCC",
    "Securities and Exchange Commission": "SEC",
    "National Credit Union Administration": "NCUA",
    "General Services Administration": "GSA",
    "Agency for International Development": "USAID",
    "International Trade Commission": "USITC",
    "Trade Representative, Office of United States": "USTR",
    "Environmental Protection Agency": "EPA",
    "Social Security Administration": "SSA",
    "National Aeronautics and Space Administration": "NASA",
    "Postal Service": "USPS",
    "Commodity Futures Trading Commission": "CFTC",
    "Prisons Bureau": "Bureau of Prisons",
    "Drug Enforcement Administration": "DEA",
    "Federal Railroad Administration": "FRA",
    "Federal Motor Carrier Safety Administration": "FMCSA",
    "International Trade Administration": "ITA",
    "Equal Employment Opportunity Commission": "EEOC",
    "Election Assistance Commission": "EAC",
}
# Sub-agency names that say nothing on their own; the department is used instead.
GENERIC = {"Office of the Secretary"}

TYPES = {"Rule": "Federal Register rule", "Proposed Rule": "Federal Register proposed rule",
         "Notice": "Federal Register notice"}
PRESIDENTIAL = {"Executive Order": "Executive order", "Proclamation": "Proclamation",
                "Memorandum": "Memorandum", "Notice": "Presidential notice"}
BIDEN = "2021-01-20"


# Agencies the explorer had before the Federal Register was added. A sub-agency
# of one of these departments that the explorer does not list (USDA's Farm
# Service Agency, HHS's Administration for Children and Families) is folded
# into the department; other agencies keep their own names.
EXPLORER = {"CDC", "CMS", "FDA", "NIH", "OSHA", "FEMA", "IRS", "HHS", "ED", "VA", "Treasury", "USDA",
            "DOL", "DHS", "SBA", "CISA", "GAO"}


def agency(names: list[str], published: str) -> str:
    """The issuing agency, as the explorer names it."""
    if names and names[0] == "Executive Office of the President":
        return "White House (Biden)" if published >= BIDEN else "White House (Trump)"
    if not names:
        return "Federal Register"
    lead = AGENCIES.get(names[0], names[0])
    sub = AGENCIES.get(names[1], names[1]) if len(names) > 1 and names[1] not in GENERIC else None
    if sub in EXPLORER or (sub and lead not in EXPLORER):
        return sub
    return lead


def kind(fr_type: str, subtype: str) -> str:
    if fr_type == "Presidential Document":
        return PRESIDENTIAL.get(subtype, "Presidential document") + " (Federal Register)"
    return TYPES.get(fr_type, "Federal Register document")


def keep(title: str) -> bool:
    return bool(TITLE.search(title)) and not DROP.search(title)


def documents(path: Path, entry_topics) -> list[dict]:
    """Corpus entries from build/federal-register.tsv.

    `entry_topics(title, key, agency)` gives the topics (classify.topics).
    """
    if not path.exists():
        return []
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    docs = []
    for r in csv.DictReader(lines, delimiter="\t"):
        if not r["timestamp"]:
            continue
        e = {"agency": r["agency"], "title": r["title"], "langs": [], "type": r["type"],
             "month": r["published"][:7], "day": r["published"],
             "url": f"https://web.archive.org/web/{r['timestamp']}/{r['original']}", "fmt": "PDF"}
        if r["type"] == "Federal Register notice":
            e["nc"] = 1
        found = entry_topics(r["title"], r["key"], r["agency"])
        docs.append(e | ({"topics": found} if found else {}))
    return docs


def rows(api_docs: list[dict], caps: dict) -> list[list[str]]:
    """TSV rows from FederalRegister.gov API results and a Wayback lookup.

    `caps` maps the govinfo path after /content/pkg/ (e.g.
    "FR-2020-09-04/pdf/2020-19654.pdf") to [timestamp, original] or None.
    """
    out = []
    for d in api_docs:
        if not keep(d["title"]):
            continue
        path = d["pdf_url"].split("/content/pkg/", 1)[1]
        cap = caps.get(path) or ["", d["pdf_url"]]
        names = [a.get("name") or a.get("raw_name") or "" for a in d.get("agencies") or []]
        out.append([f"govinfo.gov/content/pkg/{path}", d["publication_date"], cap[0], cap[1],
                    agency(names, d["publication_date"]), kind(d["type"], d.get("subtype") or ""),
                    d["document_number"], " ".join(d["title"].split())])
    out.sort(key=lambda r: (r[1], r[6]))
    return out


HEADER = ["key", "published", "timestamp", "original", "agency", "type", "document_number", "title"]
