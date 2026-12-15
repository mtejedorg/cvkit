# Architect facts: cvkit

## Orient
- `CLAUDE.md`: skills table, setup, repository structure, compile and verify commands, design philosophy.
- One project in three repos: cvkit (this repo, public: skills and toolchain), career-personal
  (private workspace: profile, applications, generated packages, portfolio source) and
  mtejedorg.github.io (public: live portfolio hub; a push publishes).
- Skills: `.claude/skills/{cv-builder,portfolio,linkedin,footprint}/SKILL.md`; cv-builder rule
  files `01`…`06` in the same folder. Toolchain: `cvtool/`; CLIs at the repo root.
- Design notes: `docs/superpowers/specs/`.
- Backlog: remote store, project `career_personal`, component `cvkit`.

## Specialists
- No project routing table: the shared routing rules apply. Skill tasks follow the skill's own
  SKILL.md (table in `CLAUDE.md`).

## Rules the review enforces
- Nothing is claimed that its source (the candidate profile, a repo's own docs) does not back;
  gaps become questions, never filler.
- No personal data in tracked files: only the fictional sample candidate (Alex Rivera,
  `examples/Northwind_Labs/`, `tests/` fixtures). `python privacy_check.py` is the pre-commit
  hook (`git config core.hooksPath .githooks`); before any push run
  `python privacy_check.py --history`.
- The CV header keeps the phone inside `<span class="private">` (cv-builder
  `01-structure-and-style.md`, section G), which `--public` removes.
- SKILL.md frontmatter must parse as YAML (quote a description that contains `: `); covered by
  `tests/test_skill_frontmatter.py`.
- Skill copies installed in the workspace (`career-personal/.claude/skills/`) are synced from
  this repo, never edited there first.
- Tests: `python -m pytest -q` must pass.

## Wrap-up
- `python -m pytest -q`, `python privacy_check.py --history`.
- `site/` changes deploy through `.github/workflows/pages.yml` on push to `main`.
- `/housekeeping`: backlog (`career_personal`), MemPalace wing `cvkit`.
