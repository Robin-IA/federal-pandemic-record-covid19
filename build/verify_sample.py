#!/usr/bin/env python3
"""Check the corpus rule on a random sample of links (#43).

The rule: every link replays a PDF or an official issuance, not a hub page, a
search page, a 404 shell or a redirect stub. This replays a random sample of
corpus.js's links, a few per agency, and records what each one gives back.

Each link is asked for in Wayback's raw mode (`<timestamp>id_/`), which returns
the capture's own bytes without the Wayback toolbar, so a PDF starts %PDF.

    python3 build/verify_sample.py                 # 10 per agency, about 230 links
    python3 build/verify_sample.py --per-agency 25 --seed 7

Writes data/verify-sample.jsonl, one line per link, and prints a table: per
agency, how many links gave each result. Run it before quoting a count, and
again after a big rebuild.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

UA = "ia-federal-pandemic-record/0.1 (Democracy's Library; verify_sample.py)"
WAYBACK = re.compile(r"^https://web\.archive\.org/web/(\d{4,14})/(.+)$")
READ = 64 * 1024  # enough to tell a stub from a page, without downloading whole PDFs

# What a link can give back. Only the first two keep the corpus rule.
OK = ("file", "issuance")
RESULTS = ("file", "issuance", "small page", "redirect stub", "not found", "error")

REDIRECT = re.compile(rb"<meta[^>]+http-equiv=[\"']?refresh|window\.location(\.href)?\s*=|location\.replace\(", re.I)
NOT_FOUND = re.compile(rb"<title>[^<]*(page not found|404|not found|error)[^<]*</title>", re.I)


def raw(url: str) -> str:
    """The Wayback raw-mode address for a corpus link: /web/<ts>id_/<url>."""
    m = WAYBACK.match(url)
    return f"https://web.archive.org/web/{m.group(1)}id_/{m.group(2)}" if m else url


def judge(status: int, ctype: str, body: bytes) -> str:
    """What a replay gave back, from its status, content type and first bytes."""
    if status == 404 or status == 410:
        return "not found"
    if status >= 400:
        return "error"
    head = body[:8]
    if head.startswith(b"%PDF") or head.startswith(b"PK\x03\x04") or head.startswith(b"\xd0\xcf\x11\xe0"):
        return "file"
    if "pdf" in ctype or "spreadsheet" in ctype or "msword" in ctype or "officedocument" in ctype:
        return "file"
    if REDIRECT.search(body[:4096]) and len(body) < 4096:
        return "redirect stub"
    if NOT_FOUND.search(body[:4096]):
        return "not found"
    # CDC's moved pages are about 1 KB; a real issuance page is tens of KB.
    if len(body) < 2048:
        return "small page"
    return "issuance"


def replay(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(raw(url), headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(READ)
            return {"status": r.status, "type": r.headers.get("Content-Type", ""), "bytes": len(body),
                    "result": judge(r.status, r.headers.get("Content-Type", ""), body)}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "type": "", "bytes": 0, "result": judge(e.code, "", b"")}
    except Exception as e:  # network trouble is recorded, not a verdict on the link
        return {"status": 0, "type": "", "bytes": 0, "result": "error", "error": str(e)[:200]}


def sample(docs: list[dict], per_agency: int, seed: int) -> list[dict]:
    """Up to per_agency documents from each agency, chosen at random but repeatably."""
    rng, by = random.Random(seed), defaultdict(list)
    for d in docs:
        by[d["agency"]].append(d)
    return [d for agency in sorted(by) for d in rng.sample(by[agency], min(per_agency, len(by[agency])))]


def load_corpus(path: Path) -> list[dict]:
    s = path.read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["docs"]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--corpus", type=Path, default=root / "corpus.js")
    ap.add_argument("--out", type=Path, default=root / "data" / "verify-sample.jsonl")
    ap.add_argument("--per-agency", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between requests")
    args = ap.parse_args()

    picked = sample(load_corpus(args.corpus), args.per_agency, args.seed)
    print(f"replaying {len(picked)} links", file=sys.stderr)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    table: dict[str, Counter] = defaultdict(Counter)
    with args.out.open("w", encoding="utf-8") as sink:
        for i, d in enumerate(picked, 1):
            r = replay(d["url"]) | {"agency": d["agency"], "title": d["title"], "type": d["type"], "url": d["url"]}
            table[d["agency"]][r["result"]] += 1
            sink.write(json.dumps(r, ensure_ascii=False) + "\n")
            if r["result"] not in OK:
                print(f"  {r['result']:<13} {d['agency']:<22} {d['url']}", file=sys.stderr)
            if i % 25 == 0:
                print(f"  ... {i}/{len(picked)}", file=sys.stderr)
            time.sleep(args.pause)

    print(f"\n{'agency':<26}" + "".join(f"{r:>14}" for r in RESULTS), file=sys.stderr)
    total = Counter()
    for agency in sorted(table):
        total.update(table[agency])
        print(f"{agency:<26}" + "".join(f"{table[agency][r]:>14}" for r in RESULTS), file=sys.stderr)
    print(f"{'all':<26}" + "".join(f"{total[r]:>14}" for r in RESULTS), file=sys.stderr)
    checked = sum(total.values()) - total["error"]
    good = sum(total[r] for r in OK)
    if checked:
        print(f"\nkept the corpus rule: {good} of {checked} links checked ({good / checked:.0%}); "
              f"{total['error']} could not be reached", file=sys.stderr)


if __name__ == "__main__":
    main()
