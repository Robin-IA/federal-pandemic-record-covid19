# The Federal Pandemic Record

COVID-19 as the U.S. federal government told it on its own websites, from
December 2019 to the end of the Public Health Emergency on 11 May 2023,
preserved by the Wayback Machine.

**Live at <https://internetarchivecanada.github.io/federal-pandemic-record-covid19/>**

*Picking this up? → [PICKUP.md](PICKUP.md)*

## Where the code lives

**Develop at [Robin-IA/federal-pandemic-record-covid19](https://github.com/Robin-IA/federal-pandemic-record-covid19).**
Branches, pull requests and new issues go there.
[internetarchivecanada/federal-pandemic-record-covid19](https://github.com/internetarchivecanada/federal-pandemic-record-covid19)
is the **mirror**: it receives `main` once work is merged, and its GitHub Pages
serves the explorer at the address above. Never commit or open a pull request
there. In a checkout, `origin` is Robin-IA and `canada` is the mirror:

```bash
git push canada main
```

Both are public, because GitHub Pages needs a public repository.
The issues filed before 6 November 2026 stay on the mirror.

Two views, both drawn from Wayback captures:

- **Documents**: what CDC, HHS, the White House and other agencies published.
  Every link should replay a PDF or an official issuance, with translations of
  one document folded into a single record.
- **Pages over time**: how a short list of key pages changed month by month.
  This includes the months when a page CDC had moved was only a 1 KB redirect.

## Building

GitHub Pages serves `index.html`, `app.js` and `corpus.js` from the root of `main`.
`corpus.js` is built from the pipeline's outputs, which are not committed:

```bash
python3 build/harvest.py
```

```bash
python3 build/dates.py
```

```bash
python3 build/languages.py
```

```bash
python3 build/titles.py
```

`titles.py` needs `pypdf`, and `cryptography` for PDFs encrypted with an
empty password (`pip install pypdf cryptography`). It reads each PDF still
titled from its file name from Wayback, about
4,600 (a full run took about 5 hours, 9 Nov 2026), so it is the slow step: run it when no harvest is running. It resumes
where it stopped, and `build_site.py` works without it.

The keyword filters let in some documents that are not about COVID-19. When
a hand read rejects one, add its key and the reason to `build/exclude.tsv`;
`build_site.py` leaves it out and reports any key that matches nothing.

The "Pages over time" view reads `data/pages-monthly.txt`. To add a page,
list it in `build/pages.tsv` and measure it; pages already measured are kept:

```bash
python3 build/pages.py
```

```bash
python3 build/build_site.py
```

To look at the page locally, serve the repository root and open
<http://localhost:8948/>:

```bash
python3 -m http.server 8948
```

Before quoting a count, check a random sample of links against the corpus
rule (10 per agency; writes `data/verify-sample.jsonl`):

```bash
python3 build/verify_sample.py
```

Tests: `python3 -m unittest discover -s tests`.

The pipeline is laid out in PICKUP.md. It follows
[Letters from Congress](https://github.com/internetarchivecanada/congressional-letters):
one static page, a small index, and every number derived from the data at
build time.

## Credits

Built by Robin Fay, Project Manager, Digital Collections, Democracy's
Library.

Images: the SARS-CoV-2 illustration in the header is by Alissa Eckert and Dan
Higgins at the CDC ([public domain](https://commons.wikimedia.org/wiki/File:SARS-CoV-2_without_background.png)).
The microscope image on the About page is by NIAID-RML
([CC BY 2.0](https://commons.wikimedia.org/wiki/File:Novel_Coronavirus_SARS-CoV-2.jpg)).
Both are resized copies in `img/`, because the page loads images only from
itself.
