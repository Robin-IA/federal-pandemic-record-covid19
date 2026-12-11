# Security and accessibility checks

**Status: passing.** All three checks passed on 2026-12-11, on `main` at `b52824e` plus the fixes in this branch. Nothing is open. Advisory items below are optional.

| | |
|---|---|
| Explorer | https://github.com/Robin-IA/federal-pandemic-record-covid19 |
| Commit | `b52824e` on `main`, with the fixes on `pre-publish-checks` |
| Date | 2026-12-11 |
| Pages checked | `./#overview`, `./#documents`, `./#pages`, `./#archive`, `./#about`, plus `./#overview?month=2020-03` (month view) and `./#documents?lang=Spanish&topic=Masks&sort=title` (language, topic and sort) |
| Widths and themes | 1280 px and 320 px, light and dark (28 page loads) |
| Served from | repository root, served locally, site fonts loaded |
| Standard | WCAG 2.2 Level AA |
| Security references | OWASP Top 10:2025 and ASVS 5.0.0 |
| Tools | axe-core 4.14.1, html5lib, ruff 0.16 (E, F, B), bandit 1.9, headless Chromium |
| Reviewed by | Claude (claude-opus-5-5), the explorer-checks procedure run by hand (the skill was not available in this session) |

## Summary

| Check | Result | Must fix | Needs review | Advisory |
|---|---|---:|---:|---:|
| Code validity | Pass | 0 | 0 | 4 |
| Code security | Pass | 0 | 0 | 3 |
| Accessibility (WCAG 2.2 AA) | Pass | 0 | 0 | 0 |

## What changed since the 7 November checks

Checked because they are new: URL state (#46), Sort (#49), the Published in language menu and per-language links (#52), Download CSV/JSON (#47), How to cite (#48), document types and the Topic facet (#41, #42), compare-text links (#51) and the month view (#69), plus the build changes (`classify.py`, `verify_sample.py`, `import_harvest_rows.py`, exclude list).

Fixed in this run:
- **Month view heading** was an `h3` straight after the page `h1` (axe `heading-order`); now `h2`.
- **Previous/next month buttons** had `aria-label`s ("Previous month") that did not contain their visible text ("‹ Feb 2020"), failing 2.5.3 Label in Name (axe `label-content-name-mismatch`); the labels are removed and the words moved to `title`.
- **Font link**: two bare `&` in the Google Fonts URL were HTML parse errors; now `&amp;`.
- Two lint findings in new build code (a lambda assigned to a name; `zip()` without `strict=`).

## Standards met

Checked 11 December 2026 on the pages listed above:

- **WCAG 2.2 Level AA**: every Level A and AA success criterion, by automated tests and a manual review of each criterion (checklists under each check below).
- **WCAG 2.1 Level AA** and **WCAG 2.0 Level AA**, which WCAG 2.2 includes. 4.1.1 Parsing is covered by the code validity check (no HTML parse errors, no duplicate ids).
- These are the web content requirements of **Section 508** (US federal; WCAG 2.0 AA) and **EN 301 549** clause 9 (WCAG 2.1 AA).
- Security was checked against the OWASP Top 10:2025 risks and ASVS 5.0.0 chapters that apply to an explorer. That is not an ASVS verification at any level.

## What a pass means

Each check combines automated tools with a review of the code and pages against a written checklist. A pass means neither found anything open on the date above. It is a self-assessment, not third-party certification. Automated testing finds a minority of accessibility barriers; testing with people who use assistive technology is still worth doing, and a change to the explorer needs a re-run.

## Code validity

No open items. `index.html` parses with no errors and no duplicate ids.

<details><summary>Advisory (4)</summary>

| Item | Where | Note |
|---|---|---|
| `zip()` without `strict=` (B905) | `build/build_site.py:276`, `build/harvest.py:216`, `build/pages.py:53` | Older code; the pairs are built to match. Optional. |
| Multiple imports on one line (E401) | `tests/test_titles.py:95` | Style only. |

</details>

## Code security

No open items.

<details><summary>Manual checklist (4 pass, 0 fail, 5 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| No secrets | pass | None in the repository. The build reads only public CDX and Wayback replay endpoints; `verify_sample.py` reads only Wayback replays of corpus links. |
| Untrusted data is escaped | pass | Every innerHTML sink traced (`app.js` facets, histogram, month select, month view, document rows, Pages over time, cards). New data reaching the page (topic names, document types and formats, language names, per-language links, compare links) goes through `esc()`; counts through `fmtN()`; month labels from `MONTHS`. Citation dates are set with `textContent`. Downloads are built as Blobs, never as markup. The meta CSP (`script-src 'self'`) is unchanged. |
| URLs from data are safe | pass | Document and language links are Wayback addresses written by the build (`https://web.archive.org/web/…`) and escaped. Compare links are the literal `https://wayback-labs.sf.archive.org/wayback-changes/compare/` with `encodeURIComponent()` parameters, then escaped. URL state read from the hash is checked against the data's own agencies, types, topics, languages, months and sort names; anything else is dropped. |
| CSV injection | pass | Download cells that start with `= + - @`, tab or CR get a leading apostrophe; quotes, commas and line breaks are quoted (OWASP CSV injection). |
| Third-party code is pinned | n/a | No third-party scripts. Google Fonts CSS only. |
| No mixed content | pass | All resources https; logos served from `img/`. |
| Server input is validated | n/a | Static site on GitHub Pages; no server. |
| Dependencies have no known vulnerabilities | n/a | No requirements file; build scripts use the standard library only. |
| Errors do not leak | n/a | Static site. |

</details>

<details><summary>Advisory (3)</summary>

| Id | Item | Where | Note |
|---|---|---|---|
| B310 | URL open for permitted schemes | `build/harvest.py:171`, `build/titles.py:200`, `build/verify_sample.py:73` | Each opens only `https://web.archive.org/...` addresses the script builds; nothing from outside chooses the scheme. |
| B311 | Standard pseudo-random generator | `build/verify_sample.py:85` | Chooses a repeatable sample of links to check; not security-relevant. |

</details>

## Accessibility (WCAG 2.2 AA)

No open items. axe-core reported no violations on any of the 28 page loads (7 views × 2 widths × 2 themes), and no page scrolled sideways at 320 px.

<details><summary>Manual checklist (21 pass, 0 fail, 2 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| 1.1.1 Non-text content | pass | Month select carries the histogram's data as text; the month view's bars are labelled by their topic names and counts as text. |
| 1.3.1 Info and relationships | pass | Headings h1 then h2 in every view, including the month view and the new About sections (Document types, Topics, How to cite). New menus (Published in, Sort) have visible labels. |
| 1.3.2 Meaningful sequence | pass | DOM order matches visual order. |
| 1.4.1 Use of color | pass | A ticked topic in the month view is also bold and `aria-pressed`. |
| 1.4.3 Contrast (minimum) | pass | New elements use the existing ink, muted and accent tokens; axe color-contrast passed in light and dark. |
| 1.4.11 Non-text contrast | pass | Month-view bars use --accent on --surface, as the histogram does. |
| 1.4.4 Resize text / 1.4.12 Text spacing / 1.4.10 Reflow | pass | No horizontal scroll at 320 px in any view; the month view's topic column narrows. |
| 2.1.1 Keyboard | pass | Topic rows, previous/next, All months, Sort, Published in and the download buttons are native buttons and selects. |
| 2.1.2 No keyboard trap | pass | |
| 2.4.1 Bypass blocks | pass | Views are in `<main id="main">`. |
| 2.4.3 Focus order | pass | After a topic or month button re-renders the view, focus returns to the same button. "How to cite them" moves focus to the How to cite heading. |
| 2.4.4 Link purpose | pass | "Spanish version", "compare text" (with a title saying what it compares), "How to cite them". |
| 2.4.6 Headings and labels | pass | |
| 2.4.7 Focus visible | pass | `button:focus-visible` outline covers the new buttons. |
| 2.4.11 Focus not obscured | pass | The How to cite heading scrolls below the sticky tabs (`scroll-margin-top`). |
| 2.5.3 Label in name | pass | Fixed in this run (previous/next month). |
| 2.5.8 Target size | pass | New targets are buttons at least 24 px tall or inline text links. |
| 2.2.2 Pause, stop, hide | n/a | Nothing moves or auto-updates. |
| 3.1.1 Language of page | pass | lang="en". |
| 3.2.2 On input | pass | Menus filter the list in place; no change of context. |
| 3.3.2 Labels or instructions | pass | |
| 4.1.2 Name, role, value | pass | Topic rows expose `aria-pressed`. |
| 4.1.3 Status messages | pass | #count and #count-b have role="status". |
| 1.2.x Media | n/a | No audio or video. |

</details>
