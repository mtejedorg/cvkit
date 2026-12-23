# cvkit — career tooling skills

Claude Code skills with one rule: nothing is claimed that its source does not back. cv-builder and linkedin share one private fact file about you; portfolio reads the project repo's own documents. Install the plugin, write your profile, point the skills at a posting, a repo or your LinkedIn page.

## Skills and entry points

| Task | Follow |
|---|---|
| Any CV, cover-letter or job-application task | **[cv-builder/SKILL.md](plugins/cvkit/skills/cv-builder/SKILL.md)**: workspace resolution, JD analysis with a question for every gap, fit check and saved `JD.md`, positioning profile and proof points, drafting within a length budget, humanization, fresh-context review, format and truth gates with an evidence score, A4 PDFs, one per document (generic ones without the phone, company ones with it), write-back to the profile and the applications log, outcomes. |
| A portfolio site, a project page for a repo, GitHub Pages, a project card or preview | **[portfolio/SKILL.md](plugins/cvkit/skills/portfolio/SKILL.md)**: hub and project roles, the `portfolio.json` contract, captures, Pages workflow, discovery through the git remote and `gh`. |
| Anything LinkedIn: headline, About, experience, skills, posts, recruiter replies, settings, job alerts | **[linkedin/SKILL.md](plugins/cvkit/skills/linkedin/SKILL.md)**: audit against the profile, paste-ready sections within limits, posts and messages, a record of what is live. |
| What is public about you or one of your handles, cleaning up old accounts, checking an alias | **[footprint/SKILL.md](plugins/cvkit/skills/footprint/SKILL.md)**: handle scan, deeper research, ranked actions, re-check. |

## Setup

1. **Install the plugin.** This repo is a Claude Code plugin marketplace (`mtejedorg-cvkit`) with one plugin, `cvkit`: the four skills plus the toolchain and templates they use.

   ```bash
   claude plugin marketplace add mtejedorg/cvkit
   claude plugin install cvkit@mtejedorg-cvkit
   pip install PyMuPDF markdown Pillow
   ```

   PDF rendering uses Microsoft Edge (headless). The script finds it at the standard Windows, macOS and Linux paths, or set `EDGE_PATH`. The plugin is versioned (`version` in `plugins/cvkit/.claude-plugin/plugin.json`): `claude plugin update cvkit@mtejedorg-cvkit` brings a new release, and a change under `plugins/cvkit/` reaches installed copies only once that version is bumped.

   *Working on the skills themselves?* Fork or clone the repo instead and start Claude Code with `claude --plugin-dir ./plugins/cvkit`, which loads the skills from your checkout. A fork is its own marketplace: `claude plugin marketplace add <you>/cvkit`.

2. **Choose where your private data lives.** A folder or private repo of your own that holds `_private/` and `_generated/`. The scripts and the skills resolve this workspace in order:
   1. the `CV_WORKSPACE` environment variable;
   2. the current directory, if it contains `_private/`. Open Claude Code in your private folder and nothing else is needed;
   3. in a clone only: `workspace` in `cvkit.config.json` at the clone root (copy `cvkit.config.example.json`; it is gitignored), then the clone root itself, where `_private/` and `_generated/` are gitignored.

3. **Write your candidate profile.** Ask cv-builder to copy the profile template (`templates/candidate_profile_template.md` in the plugin) to `<workspace>/_private/candidate_profile_<your-name>.md` and fill it in. The headings are a contract with the skill; [05-profile-schema.md](plugins/cvkit/skills/cv-builder/05-profile-schema.md) explains each section. The parts that matter most:
   - **Positioning profiles**: one per kind of role you apply to, each with a 50–70 word summary and three leading proof points.
   - **Proof points**: your strongest verifiable claims, ranked, with the evidence behind each.
   - **Skills with a depth level** (`production`, `working`, `academic`, `evaluated`, `supervised`). The depth decides how the skill may word a claim, and anything below `working` counts as a gap the skill must ask about.
   - **Verified metrics** inside each role, with how and when each number was confirmed. Numbers anywhere else are not used.
   - **Not claimable**: things you have confirmed you do not have. Never claimed, never asked again.
   - **Preferences**: how many numbers you like in a CV, output language, photo rules.

   **Do not edit the profile by hand during a tailoring session.** The skill writes every answer you give back into it (Phase 7) and shows you the exact lines, so the file stays consistent.

4. **Privacy check.** Copy `templates/privacy_patterns.example.txt` (in the plugin) to `<workspace>/_private/privacy_patterns.txt` and list your email, phone spellings and private file names. The skills run `privacy_check.py --paths <site folder>` against it before anything is published. In a clone, also enable the pre-commit hook once:

   ```bash
   git config core.hooksPath .githooks
   ```

   `python privacy_check.py` fails if any tracked file of the clone contains one of your patterns.

5. **In a clone, run the tests** to confirm the toolchain works on your machine:

   ```bash
   pip install pytest
   python -m pytest -q
   claude plugin validate .
   ```

6. **Tailor.** Open Claude Code in your private folder and say: "Tailor my CV for `<posting URL or pasted text>`". Answer its questions about gaps. Results land in `<workspace>/_generated/<Company_Role>/`.

## Repository structure

```
cvkit/
├── .claude-plugin/marketplace.json   # the marketplace: one plugin, source ./plugins/cvkit
├── plugins/cvkit/                    # the plugin: everything an install gets, nothing outside it
│   ├── .claude-plugin/plugin.json
│   ├── skills/cv-builder/            # SKILL.md + 01…06 rule files
│   ├── skills/portfolio/             # SKILL.md + references/ + assets/ + scripts/portfolio_tool.py
│   ├── skills/linkedin/              # SKILL.md + references/ + assets/
│   ├── skills/footprint/             # SKILL.md + scripts/footprint.py
│   ├── evals/<skill>/<case>/         # test cases for `claude plugin eval`
│   ├── cvtool/                       # toolchain: workspace, compile, verify, lint, score, privacy
│   ├── templates/                    # A4 HTML/CSS template, profile, JD and log templates, personas, privacy patterns example
│   ├── compile_all_pdfs.py           # CLI: Markdown -> A4 PDF (--public drops the phone)
│   ├── verify_pdf.py                 # CLI: page caps, text layer, order, forbidden text
│   ├── lint_cv.py                    # CLI: length budget and wording rules on the Markdown
│   ├── score_cv.py                   # CLI: 0–100 score computed from JD.md and the CV
│   └── privacy_check.py              # CLI: no personal data in tracked files
├── compile_all_pdfs.py, verify_pdf.py, lint_cv.py, score_cv.py, privacy_check.py
│                                     # clone entry points: each forwards to the script of the same name in plugins/cvkit/
├── tests/                            # pytest suite with fictional fixtures (pytest.ini puts plugins/cvkit on the path)
├── examples/Northwind_Labs/          # fictional sample CV (Markdown + compiled PDF)
├── site/                             # static explainer site
├── docs/superpowers/specs/           # design notes
├── compile_pdfs.ps1 / .bat           # interactive compile launcher (Windows, clone only)
├── cvkit.config.example.json
└── .githooks/pre-commit

<workspace>/                          # yours, private, never in this repo
├── _private/candidate_profile_<name>.md
├── _private/privacy_patterns.txt
├── _private/applications_log.md
└── _generated/<Company_Role>/        # one folder per application
```

The skills name the plugin folder `<cvkit>`; Claude Code fills it in from `${CLAUDE_PLUGIN_ROOT}` when it loads a skill. A plugin is installed as a copy of `plugins/cvkit/` alone, so a file a skill or script needs at run time goes inside that folder.

## Compile and verify

From a clone, as below. From the installed plugin the skills run the same scripts by their path in the plugin folder.

```bash
python compile_all_pdfs.py "<Folder>"                 # all .md in <workspace>/_generated/<Folder>/
python compile_all_pdfs.py "<Folder>" --public        # same PDFs without the phone number: for the Generic* folders a website offers
python compile_all_pdfs.py "<Folder>" --lang es       # document language (HTML lang and PDF tag), default en
python verify_pdf.py "<pdf>" --max-pages 2 --contains "<name>" --contains "<email>" \
  --order "Professional Summary" --order "Professional Experience" --order "Core Competencies" --order "Education"
python verify_pdf.py "<generic pdf>" --forbids "<phone digits>"
python lint_cv.py "<Folder>"                          # summary 50–70 words, ≤ 7 bullets of ≤ 35 words, letter ≤ 380 words, banned phrases
python score_cv.py "<Folder>"                         # evidence, placement, content and keywords from JD.md and the CV
```

The CV header must follow the HTML convention in [01-structure-and-style.md](plugins/cvkit/skills/cv-builder/01-structure-and-style.md) (section G): the phone number sits inside `<span class="private">`, which is what `--public` removes.

## Design philosophy

- **Never lie.** A posting item the profile does not support at `production` or `working` depth is a question, however small. A "no" is recorded so it is never claimed later.
- **Lead with the strongest proof.** The summary, the first bullets and the cover letter's opening carry the three proof points chosen for this posting.
- **Adapt to the offer.** A named positioning profile per role family, content ordered by what the posting values, a length budget so the result reads well on paper.
- **Humanized, not detector-evasion.** The humanization pass rewrites for natural tone while preserving every fact. No translation chains.
- **Fresh-context review.** A subagent with no memory of the drafting critiques the result.
- **Verified PDFs.** Page caps, clean text layer, section order and contact details are checked by script, then by eye.
- **Private by construction.** Workspace outside the repo, privacy check on every commit, generic CVs for the web built without the phone.

## Reviewer personas

Every skill puts its output in front of a panel of readers before you see it: a recruiter screener, the tracking-system parser and a generic hiring manager ship in the plugin's `templates/personas/`. The readers who matter most, the people who would hire you for the roles you target, are yours to define: say "create a persona for <role or company type>" and the skill drafts one into `<workspace>/_private/personas/` from your positioning profiles and past postings. A CV panel uses only the personas relevant to that posting; the portfolio and LinkedIn panels use all of them, because those pages face everyone. Rules in [06-persona-review.md](plugins/cvkit/skills/cv-builder/06-persona-review.md).

## Testing the skills

The plugin has test cases under `plugins/cvkit/evals/<skill>/<case>/` (a prompt, an expected outcome, graders, input files). With Claude Code 2.1.269 or later, from the repo root: `claude plugin eval plugins/cvkit --allow-tools Write,Edit,Bash --scaffold`; add `--case <name>` for one case. These are real model runs and are billed.

## Git and privacy

- Commit the plugin (skills, toolchain, templates), tests, examples and site freely. Never commit anything from your workspace.
- `privacy_check.py` runs as the pre-commit hook. Keep your patterns file current.
- Before every push or publish run `python privacy_check.py --history`: it scans every commit reachable from `HEAD` (diffs, messages, author and committer) and prints the identities it saw. Commits may carry your noreply address or your personal email; check that the list holds only addresses you chose to show. `--all-refs` also covers other branches and tags.
- Fictional examples only (the repo's sample candidate is Alex Rivera at fictional companies). Never use real application folders as examples.

## Dependencies

- Python 3.10+, `PyMuPDF`, `markdown`, `Pillow` (portfolio previews); `pytest` for the tests
- Microsoft Edge for headless PDF rendering (or set `EDGE_PATH`)

## References

- [ai-job-search](https://github.com/MadsLorentzen/ai-job-search) by Mads Lorentzen: the drafter/reviewer pattern and the PDF/ATS verification idea this skill adapts.

## Housekeeping
- MemPalace: enabled, wing `cvkit`
- graphify: enabled
- Backlog: enabled, remote `career_personal` (default branch `main`)
- Docs: enabled, `README.md`, `docs/`, `examples/`, `plugins/`, `site/`, `tests/`
- Tests CI: enabled (`.github/workflows/tests.yml`)
- Test command: python -m pytest -q
- Last housekeeping: a712123 (2026-12-15)

This repo is the public skills and tools part of a larger project. Its MemPalace wing and
backlog project are shared with the other parts; this repo is the backlog component `cvkit`.
