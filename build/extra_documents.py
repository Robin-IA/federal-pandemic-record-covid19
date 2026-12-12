"""Documents added by hand from a Wayback lookup, one row each (#35, #36).

build/extra-documents.tsv lists documents that no harvested source reaches:
each row names the document, its agency and type, the date it carries
(published day as YYYY-MM-DD, or the month first saved as YYYY-MM), and the
first Wayback capture of it. A row may name other-language versions
("Spanish=<timestamp> <original>", separated by " | ").
"""
from __future__ import annotations

import csv
from pathlib import Path

HEADER = ["key", "agency", "type", "date", "timestamp", "original", "fmt", "title", "versions"]


def wayback(ts: str, original: str) -> str:
    return f"https://web.archive.org/web/{ts}/{original}"


def documents(path: Path, entry_topics) -> list[dict]:
    if not path.exists():
        return []
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    docs = []
    for r in csv.DictReader(lines, delimiter="\t"):
        e = {"agency": r["agency"], "title": r["title"], "langs": [], "type": r["type"],
             "month": r["date"][:7], "url": wayback(r["timestamp"], r["original"])}
        if len(r["date"]) == 10:
            e["day"] = r["date"]
        if r.get("fmt"):
            e["fmt"] = r["fmt"]
        tr = {}
        for v in filter(None, (r.get("versions") or "").split(" | ")):
            lang, cap = v.split("=", 1)
            ts, original = cap.split(" ", 1)
            tr[lang] = wayback(ts, original)
        if tr:
            e["langs"], e["tr"] = sorted(tr), tr
        found = entry_topics(r["title"], r["key"], r["agency"])
        docs.append(e | ({"topics": found} if found else {}))
    return docs
