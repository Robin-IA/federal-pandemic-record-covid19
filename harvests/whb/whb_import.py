"""Turn the #27 briefing-room rows gathered in Chrome into cache files and corpus.js entries.

Input: a JSON file {section: {"YYYY/MM": [[original-without-scheme, timestamp, mimetype,
statuscode, digest, length], ...]}}. Months missing from a section failed and are left
uncached, so harvest.py reports them. Rows were keyword-filtered in the browser with
harvest.KEYWORDS, the same filter clean() applies.

    python3 /home/claude/scripts/whb_import.py rows.json [--write]

Without --write it only reports and writes the hand-read list.
"""
import collections
import csv
import json
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "build"))
import build_site  # noqa: E402
import harvest  # noqa: E402
import languages  # noqa: E402

CODES = {"press-briefings": "whb-briefings", "statements-releases": "whb-statements",
         "speeches-remarks": "whb-remarks", "legislation": "whb-legislation", "blog": "whb-blog"}
FIELDS = harvest.FIELDS  # original, timestamp, mimetype, statuscode, digest, length


def main() -> None:
    src = json.loads(Path(sys.argv[1]).read_text())
    write = "--write" in sys.argv
    sources = {s["code"]: s for s in harvest.load_sources(ROOT / "build" / "sources.tsv")}
    cache = ROOT / "data" / "cdx-cache"
    new, report = [], []
    for section, months in src.items():
        code = CODES[section]
        s = sources[code]
        rows_all = []
        for m in harvest.months():
            ym = m.replace("-", "/")
            if m < "2021-01":
                rows = []          # the briefing room on bidenwhitehouse.archives.gov starts January 2021
            elif ym in months:
                rows = [dict(zip(FIELDS, ["https://" + r[0]] + r[1:])) for r in months[ym]]
            else:
                continue           # failed month: left uncached
            harvest.write_cache(cache / code / f"month-{m}.json",
                                {"method": harvest.CACHE_METHOD, "rows": rows, "prefiltered": "keywords"})
            rows_all += rows
        recs = harvest.clean(s, rows_all)
        docs = [e for e in (build_site.entry(languages.single(r), {}) for r in recs) if e]
        missing = sum(1 for m in harvest.months() if m >= "2021-01" and m.replace("-", "/") not in months)
        report.append((code, len(rows_all), len(recs), len(docs), missing))
        new += docs

    new = build_site.one_title_each(new)
    excluded = build_site.load_excluded(ROOT / "build" / "exclude.tsv")
    new = [d for d in new if harvest.canonical(d["url"].split("/", 5)[-1]) not in excluded]

    s = (ROOT / "corpus.js").read_text(encoding="utf-8")
    data = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))
    have = {d["url"] for d in data["docs"]}
    new = [d for d in new if d["url"] not in have]
    for code, rows, recs, docs, missing in report:
        print(f"{code:<17} {rows:>5} rows  {recs:>5} kept  {docs:>5} in the period  {missing} months missing")
    print(f"{len(new)} new documents")

    out = Path("/home/claude/out/whb-hand-read.tsv")
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["day", "type", "topics", "title", "url", "keep (yes/no)"])
        for d in sorted(new, key=lambda d: (d.get("day", d["month"]), d["title"])):
            w.writerow([d.get("day", d["month"]), d["type"], "; ".join(d.get("topics", [])), d["title"], d["url"], ""])
    print(f"hand-read list: {out}")
    print(collections.Counter(d["type"] for d in new).most_common())

    if write:
        data["docs"] = sorted(data["docs"] + new, key=lambda d: (d["month"], d["agency"], d["title"]))
        data["stats"]["by_agency"] = dict(collections.Counter(d["agency"] for d in data["docs"]))
        (ROOT / "corpus.js").write_text("window.CORPUS=" + json.dumps(data, separators=(",", ":"), ensure_ascii=False)
                                        + ";\n", encoding="utf-8")
        print(f"corpus.js: {len(data['docs'])} documents")


if __name__ == "__main__":
    main()
