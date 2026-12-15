# PDF Compilation & Verification

## How it works

`<cvkit>/compile_all_pdfs.py` (`<cvkit>` is defined in `SKILL.md`) converts every `.md` in `<workspace>/_generated/<Folder>/` to PDF:

1. Markdown → HTML with the `markdown` library, wrapped in `templates/cv_a4.html` + `templates/cv_a4.css` (Inter, one linear column, A4 pages with 16 mm × 18 mm margins). Inter ships in `templates/fonts/` (SIL OFL 1.1), so the PDF embeds real font subsets and the compile needs no network. Role lines become a flex row with right-aligned dates; the DOM order stays linear, so parsers read title, company, dates in sequence.
2. Headless Microsoft Edge prints real A4 pages. CSS break rules keep a role title with its first bullets and a heading with its section.
3. After Edge writes the PDF, its title is set to the file name in plain words (`CV_Alex_Rivera.md` → "CV Alex Rivera") and its author to the name in the document's `<h1>`.
4. `--lang <tag>` sets the document language (the HTML `lang` and the PDF's language tag), default `en`. Pass the output language chosen in Phase 1 (`es` for a Spanish CV), so screen readers and parsers read the right language.
5. One PDF per Markdown, under the same name. `--public` builds it with every `<span class="private">` removed (the phone) and always recompiles. Use it for the `Generic*` folders, which a website offers; build a folder for a specific company without it, so the phone stays. Never build a folder both ways.

Edge is found at the standard install paths or through `EDGE_PATH`. The workspace comes from `CV_WORKSPACE`, then the current directory if it contains `_private/`, then a cvkit clone's `cvkit.config.json` and root.

```bash
python <cvkit>/compile_all_pdfs.py "<Folder>"            # this folder, all .md files
python <cvkit>/compile_all_pdfs.py "Generic<…>" --public  # generic folders: no phone
python <cvkit>/compile_all_pdfs.py "<Folder>" --lang es  # a Spanish package: lang tag es
python <cvkit>/compile_all_pdfs.py                       # every folder, only stale PDFs
```

Never run a blanket rebuild to fix one application; target the folder. Records are skipped by name: a saved `JD.md` (it holds the fit check), a `PANEL_*.md` panel report and a `README.md` note, with their dated copies. The list is `NOT_DOCUMENTS` in `<cvkit>/cvtool/compile.py`.

## Verification (run every time, before presenting output)

```bash
# CV
python <cvkit>/verify_pdf.py "<pdf>" --max-pages 2 --contains "<full name>" --contains "<email>" \
  --order "Professional Summary" --order "Professional Experience" \
  --order "Core Competencies" --order "Education"

# Cover letter
python <cvkit>/verify_pdf.py "<pdf>" --pages 1 --contains "<full name>" --contains "<email>"

# Project portfolio
python <cvkit>/verify_pdf.py "<pdf>" --max-pages 3 --contains "<full name>"

# Generic PDF (phone must be absent)
python <cvkit>/verify_pdf.py "<generic pdf>" --max-pages 2 --forbids "<phone digits>"
```

The verifier also fails on replacement characters or `(cid:*)` markers in the text layer (fonts that did not map to text).

Visual checklist (read the PDF, the Read tool renders it):
- [ ] The header is one row: name and contact line, photo on the right if present.
- [ ] No role title sits alone at the bottom of a page.
- [ ] Page 2 of a CV is at least a third full; if it holds only Languages and a line of Education, trim page 1 instead.
- [ ] Dates are right-aligned on role lines; skills rows are one line each where possible.
- [ ] Nothing is cut off; no image placeholder for a missing photo (the compiler warns and omits it).

If anything fails: edit the Markdown, recompile, re-verify. Never edit the PDF or the intermediate HTML.

## Fit check

Phase 1, before drafting. It answers "should this application go out, and what will weigh against it?", which formatting and keywords cannot. Each line is `ok`, `risk` or `block`, with the profile line or fact that decides it:

| Line | Compare |
|---|---|
| Location and permit | posting's location, on-site/hybrid/remote and visa wording against `## Languages and mobility` and `## Identity` |
| Seniority band | posting's level (lead, manager, staff, senior, mid) against titles and years in `## Experience` |
| Domain years | years in the technology or domain the title names, counted from Experience and Projects, not from the skills list |
| Language | language the posting requires against the profile's levels |
| Mandatory credential or title | anything the posting treats as required (a named discipline, a degree, a licence) |
| Engagement type | employee, contract or freelance, direct hire, against the profile's stated preference; a marketplace or agency posting has no client yet, so rate what the posting says about how the work is offered |
| Core requirement | the three highest-ranked must-haves against `## Not claimable`; one of them listed there is a `block` |

Verdict: **strong** (all `ok`, at most one `risk`), **workable** (two or more `risk`, no `block`), **unlikely** (any `block`, or three or more `risk`). On `unlikely` the skill states the reasons and asks whether to continue. The verdict is a prediction about the screen, not a verdict on the candidate, and it never changes what the CV may claim.

## Gates and score (Phase 5, before compiling)

Two pass/fail gates come first. Failing either means fix and re-run; there is no partial credit.

- **Format gate:** `python <cvkit>/lint_cv.py "<Folder>"` is clean (length budget, banned phrases, lists, meta text); single linear column, standard headings, no tables or text in images, header per `01` section G, section order per `01` section A, skills after experience, length within budget. The compiled PDFs must then pass `<cvkit>/verify_pdf.py` in Phase 6 (page caps, text layer, order, contact details); a failure there reopens this gate.
- **Truth gate:** every claim and every number is in the profile (`verified metrics` for numbers). One claim the profile does not back, or an assumption made without asking, fails the gate: return to Phase 1 and ask.

Then score the final Markdown 0–100 with `python <cvkit>/score_cv.py "<Folder>"`. The script reads the must-have lines of `JD.md` (shape in `<cvkit>/templates/JD_template.md`) and the CV, so the number is computed, not estimated; a part `JD.md` has no data for is printed as not computed and left out of the total. Evidence is half the score because rejection emails say the experience was not close enough, never that a keyword was missing.

- **Evidence coverage (50):** take the ranked must-haves from Phase 1. Give each a weight (must-have 2, preference 1). A must-have earns its weight when the profile backs it at `production` or `working` depth (`profile:`), or when the user confirmed it in this run (`confirmed:`), and the CV shows it with evidence (a bullet, project or proof point), not only a keyword: its `cv:` phrase must be found in the CV. Score = 50 × earned weight ÷ total weight. List the uncovered must-haves by name.
- **Placement (20):** the three leading proof points (the `Proof points:` line) appear in the summary or in bullets 1–3 of the main role (12); the `cv:` phrases of covered must-haves sit in the summary or the main role block (8).
- **Content quality (15):** three points off per issue `lint_cv.py` reports on the CV and the letter. Whether bullets follow the formula and the letter's opening carries a leading proof point is the reviewer's call, outside the number.
- **Keyword match (15):** the share of backed must-haves whose `term:` (the posting's wording) appears in the CV; gaps are acknowledged, never stuffed.

Report together: gates (pass/fail each), score with the four-line breakdown, uncovered must-haves, and the fit verdict with its reasons. A high score with an `unlikely` fit is a normal outcome and the report should say so.

The score is a heuristic for catching problems, not a measurement from any real tracking system. It is recorded in `applications_log.md` with the outcome so Phase 9 can check whether it predicts anything; until about ten applications have a decided outcome, do not tune the weights.
