# cvkit

Career tooling as Claude Code skills with one rule: nothing is claimed that its source does not back. cv-builder and linkedin share one private fact file about you; portfolio reads the project repo's own documents.

| Skill | What it does |
|---|---|
| [`cv-builder`](plugins/cvkit/skills/cv-builder/) | Tailors a CV, cover letter and project portfolio to a posting: fit check, every-gap questions, proof points first, humanization, fresh-context review, gates and score, verified A4 PDFs, write-back to the profile and an applications log with outcomes. |
| [`portfolio`](plugins/cvkit/skills/portfolio/) | Builds a portfolio hub on GitHub Pages and the project sites it links to, from a small manifest contract. Owner and URLs come from the git remote; nothing is hardcoded. |
| [`linkedin`](plugins/cvkit/skills/linkedin/) | Audits and rewrites LinkedIn sections within their limits, drafts posts and messages, and recommends settings, all from the same profile. |
| [`footprint`](plugins/cvkit/skills/footprint/) | Finds what is public under your own handles, ranks what to clean up and checks that it stayed clean. Passive, own identities only, results never leave your workspace. |

Shared by the first three: the candidate profile schema with skill depth levels, the humanization checklist, a privacy check that blocks commits containing your contact details, and `--public` builds that drop the phone number from the generic CVs that go online, while the ones sent to a company keep it.

## Install

The repo is a Claude Code plugin marketplace with one plugin, `cvkit`, that holds the four skills and the toolchain they run:

```bash
claude plugin marketplace add mtejedorg/cvkit
claude plugin install cvkit@mtejedorg-cvkit
pip install PyMuPDF markdown Pillow       # the scripts' Python dependencies; PDF rendering needs Microsoft Edge
```

Then open Claude Code in the private folder that holds your `_private/` data (or set `CV_WORKSPACE` to it) and ask. Setup and the workflows are in [CLAUDE.md](CLAUDE.md). The explainer site for the whole kit is in [`site/`](site/).

## Work on it from a clone

Everything the plugin ships is in [`plugins/cvkit/`](plugins/cvkit/); the scripts at the repo root only forward to it.

```bash
pip install PyMuPDF markdown pytest Pillow
python -m pytest -q                       # toolchain tests (PDF tests need Microsoft Edge)
python compile_all_pdfs.py "<Folder>"     # Markdown -> A4 PDF for one application
python verify_pdf.py "<pdf>" --max-pages 2 --contains "<name>" --order "Professional Summary" --order "Education"
python privacy_check.py                   # no personal data in tracked files
python plugins/cvkit/skills/portfolio/scripts/portfolio_tool.py --help
claude plugin validate .                  # marketplace and plugin manifests
claude --plugin-dir ./plugins/cvkit       # Claude Code with the skills from this checkout
```

The plugin ships test cases under `plugins/cvkit/evals/<skill>/` in the layout `claude plugin eval` reads.

Adapted from the drafter/reviewer and PDF-verification ideas in [ai-job-search](https://github.com/MadsLorentzen/ai-job-search) by Mads Lorentzen. MIT licensed.
