#!/usr/bin/env python3
"""What kind of document a file is: fact sheet, guidance, poster, report, data… (#41).

The corpus's file documents were typed only by format (PDF, Excel, Word),
which says nothing about what they are. A kind comes from words in the title
and the file name, read against an ordered list of rules: the first rule that
matches names the kind. A few agencies publish one kind almost throughout
(GAO's reports), so the agency is the fallback before "Other document".

The format stays with the document as `fmt`; the kind becomes its `type`.
Issuances from the White House and the PHE declarations already carry a kind
and are left alone.
"""
from __future__ import annotations

import re
import urllib.parse

# First match wins, so the narrow kinds come before the broad ones: an
# "FAQ about the guidance" is an FAQ, a "guidance checklist" a checklist.
RULES: list[tuple[str, str]] = [
    ("Transcript", r"transcript"),
    ("FAQ", r"\bfaqs?\b|frequently asked|questions and answers|\bq ?& ?a\b|\bqa\b"),
    ("Fact sheet", r"fact ?sheets?|\bfs\b"),
    ("Checklist", r"check ?lists?"),
    ("Poster, flyer or graphic", r"posters?|flyers?|fliers?|infographics?|door ?hangers?|placards?|\bsigns?(age)?\b|"
                                 r"stickers?|postcards?|brochures?|booklets?|handouts?|11x17|8x11|8 5x11|85x11|"
                                 r"web ?graphics?|\bgraphics?\b|social media|\bbanners?\b"),
    ("Toolkit", r"tool ?kits?|playbook"),
    ("Presentation", r"slides?|presentations?|webinars?|slide deck|\bdeck\b|\bppt\b"),
    ("Letter", r"\bletters?\b|dear colleague|\bdcl\b"),
    ("Agreement or terms", r"term ?sheets?|agreement|\bcontract\b|transaction (summary|documentation)|"
                           r"loan documentation|award terms|terms and conditions|\bmou\b"),
    ("Form or template", r"\bforms?\b|templates?|worksheets?|\bapplications?\b|attestation|\bsample\b|fillable"),
    ("Guidance", r"guidance|guidelines?|recommendations?|considerations|interim|instructions?|"
                 r"how to|best practices?|protocols?|procedures?|\bguide\b|operational|criteria"),
    ("Data", r"disaster assistance update|snapshot|dashboard|\bsurvey\b|forecasts?|\bdata\b|dataset|"
             r"cumulative|case counts?|\bcases\b|deaths|hospitali[sz]ations?|\bhosp\b|\bstatistics\b|"
             r"weekly report|allocations?|\btable\b|spreadsheet"),
    ("Plan or strategy", r"\bplans?\b|strateg(y|ies)|roadmap|framework|\bhafp\b|blueprint"),
    ("Report", r"reports?|\bstud(y|ies)\b|analys[ie]s|assessments?|evaluation|review|findings|"
               r"highlights|testimony|audit|lessons learned|white paper|stories"),
    ("Memo or bulletin", r"\bmemos?\b|memorandum|bulletins?|directives?|\bpolic(y|ies)\b|flexibilit(y|ies)|"
                         r"\balerts?\b|advisory"),
    ("Press release", r"press release|news release|media advisory|statement"),
    ("Order, rule or notice", r"\border\b|interim final rule|\brule\b|regulation|federal register|waivers?|"
                              r"\bnotice\b|emergency use authori[sz]ation|declaration|determination"),
    ("Training or exercise", r"training|\bcourse\b|\bmodule\b|lesson plan|curriculum|exercises?|scenarios?"),
    # Public health advice that names no kind: CDC's "Key times to wear a mask",
    # "What you need to know", "Stop the spread". Last, so a kind named above wins.
    ("Guidance", r"steps|tips|need to know|what to (do|know)|keep (your )?\w+ healthy|when you are sick|"
                 r"stop the spread|how (not )?to wear|ways to|things (you )?(can )?do|key times|key messages|"
                 r"symptoms|clean(ing)?|disinfect|hand ?washing|wash (your )?hands|\bmasks?\b|face coverings?|"
                 r"distanc|quarantine|isolation|prevent|protect|precautions|planning|information (for|about)|"
                 r"difference between|higher risk|severe illness|testing"),
]
COMPILED = [(kind, re.compile(rx)) for kind, rx in RULES]

# GAO's files are all reports or their one-page highlights, whatever their subject's words.
AGENCY_KINDS = {"GAO": "Report"}
# Where no word names the kind: NIH's files are almost all sections of the
# COVID-19 Treatment Guidelines.
AGENCY_DEFAULTS = {"NIH": "Guidance"}
OTHER = "Other document"


def words(title: str, key: str) -> str:
    """Title and file name as one lower-case string, separators as spaces."""
    name = urllib.parse.unquote(key.rstrip("/").rsplit("/", 1)[-1])
    name = re.sub(r"\.(pdf|docx?|xlsx?|pptx?|csv|html?|aspx)$", "", name, flags=re.I)
    text = f"{title} {name}".lower()
    return " ".join(re.sub(r"[-_./,;:()\[\]]+", " ", text).split())


def kind(title: str, key: str, agency: str = "", fmt: str = "") -> str:
    """The kind of document, from its title, file name, agency and format."""
    if agency in AGENCY_KINDS:
        return AGENCY_KINDS[agency]
    text = words(title, key)
    for name, rx in COMPILED:
        if rx.search(text):
            return name
    if fmt == "Excel":
        return "Data"
    return AGENCY_DEFAULTS.get(agency, OTHER)
