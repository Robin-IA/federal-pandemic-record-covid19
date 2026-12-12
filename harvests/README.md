# harvests/

These are the scripts behind the additions made with Wayback lookups in December 2026. The raw results they read or produced are in [`../data/raw/`](../data/raw/).

Wayback refuses connections from the cloud workspace where Claude works, so these lookups ran in Robin's Chrome, through Claude in Chrome. The results were moved to GitHub, and the rows were added to the build with the Python scripts here. The build itself never runs these scripts. What they produced is committed under `build/`: `extra-documents.tsv`, `mmwr-reports.tsv`, `federal-register.tsv`, `exclude.tsv` and `translation-pairs.tsv`. That means a rebuild on the Mac needs neither Wayback nor these scripts.

The scripts are kept as a record. They refer to paths in the workspace where they ran (`/home/claude/...`), so read them as a description of what was done rather than as tools ready to run.

| Folder | Issue | What | Raw data |
|---|---|---|---|
| `browser/wayback-lookup.js` | all | The helpers pasted into the browser tab: CDX with backoff, first-capture lookup, prefix listing, hub harvest, and the move to GitHub | — |
| `whb/whb_import.py` | #27 | Biden White House briefing room: harvest rows → corpus entries and the hand-read list | `data/raw/whb/` (rows, logs, hand-read; 1716 is the final set) |
| `cdc/refold.py` | #55, #57 | Applied the cross-source CDC translation fold to `corpus.js` in place | — |
| — | #43 | Link check of a 207-link sample (`build/verify_sample.py`) | `data/raw/verify/` |
| — | #28 | MMWR COVID-19 reports and their first captures → `build/mmwr-reports.tsv` | `data/raw/mmwr/` |
| — | #38 | Federal Register candidates and govinfo PDF captures → `build/federal-register.tsv` (`build/federal_register.py`) | `data/raw/fr/` |
| `sg-hhp/hhp_titles.py` | #35, #36 | Surgeon General and Household Pulse Survey: CDX lists, and titles built from file names | `data/raw/sg-hhp/` |
| `hubs/hubs_import.py`, `hubs/batch4.py` | #31–#34 | HUD, DOT/FAA/TSA hub harvests, FEMA `documents/` and DOL UIPLs/TENs → rows in `build/extra-documents.tsv` | `data/raw/hubs/` (`wdr.txt` is the list of UIPL captures) |

The `data/` files the Mac's harvest writes (caches, `harvest.jsonl`, `documents.jsonl`) are still ignored by git. Only `data/raw/`, `data/sample/` and `pages-monthly.txt` are committed.
