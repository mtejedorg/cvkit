"""The repo is a plugin marketplace with one plugin. An installed plugin is a copy of its own
folder and nothing else, so everything the skills run or read has to live inside it."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins" / "cvkit"
SKILLS = ["cv-builder", "footprint", "linkedin", "portfolio"]
CLIS = ["compile_all_pdfs.py", "lint_cv.py", "privacy_check.py", "score_cv.py", "verify_pdf.py"]
SKILL_DOCS = sorted((PLUGIN / "skills").rglob("*.md"))


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_marketplace_lists_the_plugin_by_its_manifest_name():
    market = _json(REPO / ".claude-plugin" / "marketplace.json")
    manifest = _json(PLUGIN / ".claude-plugin" / "plugin.json")
    assert market["name"] == "mtejedorg-cvkit"
    assert [(p["name"], p["source"]) for p in market["plugins"]] == [(manifest["name"], "./plugins/cvkit")]


def test_plugin_ships_the_four_skills_and_the_repo_keeps_no_second_copy():
    assert sorted(p.parent.name for p in (PLUGIN / "skills").glob("*/SKILL.md")) == SKILLS
    assert not (REPO / ".claude" / "skills").exists()


def test_plugin_ships_the_toolchain():
    for name in CLIS:
        assert (PLUGIN / name).is_file(), name
    assert (PLUGIN / "cvtool" / "workspace.py").is_file()
    assert (PLUGIN / "templates" / "cv_a4.html").is_file()
    assert (PLUGIN / "templates" / "personas").is_dir()
    # claude.ai and Cowork refuse a plugin with a top-level bin/.
    assert not (PLUGIN / "bin").exists()


def test_skills_reach_bundled_files_through_the_plugin_variables():
    for skill in ["cv-builder", "linkedin", "portfolio"]:
        text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "`<cvkit>` = `${CLAUDE_PLUGIN_ROOT}`" in text, skill
    for skill in ["footprint", "portfolio"]:
        text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "${CLAUDE_SKILL_DIR}" in text, skill


def test_every_cvkit_path_in_the_skills_exists_in_the_plugin():
    pattern = re.compile(r"<cvkit>/([A-Za-z0-9_./-]+)")
    checked = 0
    for path in SKILL_DOCS:
        for rel in pattern.findall(path.read_text(encoding="utf-8")):
            assert (PLUGIN / rel.rstrip(".")).exists(), f"{path.relative_to(REPO)}: <cvkit>/{rel}"
            checked += 1
    assert checked > 20


def test_skills_do_not_point_at_the_old_layout():
    for path in SKILL_DOCS:
        assert ".claude/skills" not in path.read_text(encoding="utf-8"), path.relative_to(REPO)


@pytest.mark.parametrize("name", CLIS)
def test_clone_wrapper_runs_the_plugin_script(name: str):
    wrapper = subprocess.run([sys.executable, str(REPO / name), "--help"], capture_output=True, text=True)
    direct = subprocess.run([sys.executable, str(PLUGIN / name), "--help"], capture_output=True, text=True)
    assert wrapper.returncode == 0, wrapper.stderr
    assert wrapper.stdout == direct.stdout
