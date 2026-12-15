# Architect facts: cvkit

## Orient
- `CLAUDE.md`: skills table, setup, repository structure, compile and verify commands, design philosophy.
- This repo is the public skills and toolchain part of a larger project; the user's data lives
  in a private workspace outside it (`CV_WORKSPACE`, else the current directory when it holds
  `_private/`, else a clone's `cvkit.config.json` and root: `cvtool/workspace.py`).
- The repo is a plugin marketplace (`.claude-plugin/marketplace.json`, name `mtejedorg-cvkit`)
  with one plugin, `plugins/cvkit/` (`.claude-plugin/plugin.json`).
- Skills: `plugins/cvkit/skills/{cv-builder,portfolio,linkedin,footprint}/SKILL.md`; cv-builder
  rule files `01`…`06` in the same folder. Eval cases: `plugins/cvkit/evals/<skill>/<case>/`.
- Toolchain: `plugins/cvkit/cvtool/`, the five CLIs and `templates/` beside it. The CLIs at the
  repo root are forwarders for clone users; they hold no logic.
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
  `01-structure-and-style.md`, section G), which `--public` removes (generic folders only; company folders keep the phone).
- SKILL.md frontmatter must parse as YAML (quote a description that contains `: `); covered by
  `tests/test_skill_frontmatter.py`.
- An installed plugin is a copy of `plugins/cvkit/` alone: anything a skill or script needs at
  run time lives inside that folder, and no code or text is kept in two places. Skills name the
  plugin folder `<cvkit>` (`${CLAUDE_PLUGIN_ROOT}`) and their own folder `<skill>`
  (`${CLAUDE_SKILL_DIR}`); `tests/test_plugin_layout.py` checks every `<cvkit>/…` path exists.
- No top-level `bin/` in the plugin (claude.ai and Cowork refuse to install one).
- `plugin.json` carries a semver `version`. Installed copies update only when it changes, so
  bump it in every change under `plugins/cvkit/` that users should get (patch: fixes and
  wording; minor: new behaviour or files; major: a profile or workspace contract change).
- The workspace gets the skills by installing the plugin, not by copying skill folders.
- Tests: `python -m pytest -q` must pass; `claude plugin validate .` and
  `claude plugin validate plugins/cvkit` must pass.

## Wrap-up
- `python -m pytest -q`, `claude plugin validate .`, `python privacy_check.py --history`.
- `site/` changes deploy through `.github/workflows/pages.yml` on push to `main`.
- `/housekeeping`: backlog (`career_personal`), MemPalace wing `cvkit`.
