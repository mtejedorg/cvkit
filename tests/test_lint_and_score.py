from pathlib import Path

from cvtool import cvdoc
from cvtool.lint import lint_folder, lint_text
from cvtool.score import parse_must_haves, score_application

FIXTURES = Path(__file__).parent / "fixtures"

HEADER = '<div class="cv-header">\n  <div class="cv-header-text">\n    <h1>Alex Rivera</h1>\n  </div>\n</div>\n\n'
SUMMARY = " ".join(["word"] * 60)


def cv(summary=SUMMARY, bullets=None, skills_rows=3):
    bullets = bullets if bullets is not None else ["Built the billing service in Go."] * 5
    skills = "\n\n".join(f"**Group {i}:** Go, Python" for i in range(skills_rows))
    return (
        HEADER
        + f"## Professional Summary\n\n{summary}\n\n"
        + "## Professional Experience\n\n**Lead Engineer | Example Corp** *(Apr 2019 – Jul 2026, Lisbon, Portugal)*\n\n"
        + "\n".join(f"- {b}" for b in bullets)
        + "\n\n**Developer | Older Corp** *(2017 – 2019, Lisbon, Portugal)*\n\n- Maintained the reporting tools.\n\n"
        + f"## Core Competencies & Technical Skills\n\n{skills}\n"
    )


def test_clean_cv_has_no_issues():
    assert lint_text(cv(), "cv") == []


def test_summary_length_is_checked_both_ways():
    assert any("summary has 20 words" in i for i in lint_text(cv(summary=" ".join(["word"] * 20)), "cv"))
    assert any("summary has 90 words" in i for i in lint_text(cv(summary=" ".join(["word"] * 90)), "cv"))


def test_main_role_bullet_count_ignores_older_roles():
    assert cvdoc.main_role_bullets(cv()) == ["Built the billing service in Go."] * 5
    issues = lint_text(cv(bullets=["Shipped a thing."] * 8), "cv")
    assert any("main role has 8 bullets" in i for i in issues)


def test_long_bullet_and_skills_rows():
    long_bullet = " ".join(["word"] * 36)
    issues = lint_text(cv(bullets=[long_bullet], skills_rows=8), "cv")
    assert any("bullet has 36 words" in i for i in issues)
    assert any("skills block has 8 rows" in i for i in issues)


def test_banned_phrase_matches_whole_words_only():
    assert any("seamless" in i for i in lint_text(cv(bullets=["Built seamless switching."]), "cv"))
    assert lint_text(cv(bullets=["Fixed the seamlessness-test fixtures."]), "cv") == []


def test_list_without_blank_line_is_reported():
    text = cv().replace("Portugal)*\n\n- Built", "Portugal)*\n- Built", 1)
    assert any("without a blank line" in i for i in lint_text(text, "cv"))


def test_letter_word_budget():
    letter = HEADER + "**Subject: Role**\n\nDear team,\n\n" + " ".join(["word"] * 381)
    assert any("letter has" in i for i in lint_text(letter, "letter"))
    assert lint_text(HEADER + " ".join(["word"] * 300), "letter") == []


def test_lint_folder_skips_the_saved_posting(tmp_path):
    (tmp_path / "CV_Alex_Rivera.md").write_text(cv(), encoding="utf-8")
    (tmp_path / "JD.md").write_text("seamless synergy", encoding="utf-8")
    assert lint_folder(tmp_path) == {"CV_Alex_Rivera.md": []}


def test_repo_fixture_letter_is_within_budget():
    assert lint_text((FIXTURES / "short_letter.md").read_text(encoding="utf-8"), "letter") == []


JD = """## Must-haves (ranked, from Phase 1)

Proof points: "billing service"; "reporting tools"; "not in the cv"

1. (2) Go in production — profile: Go production — cv: "billing service in Go" — term: "Go"
2. (2) Kubernetes — GAP: nothing recorded
3. (2) Shipped phone games — GAP, Not claimable: none shipped
4. (1) Reporting — confirmed: maintained them — cv: "reporting tools" — term: "dashboards"
"""


def test_must_have_lines_are_parsed():
    items = parse_must_haves(JD)
    assert [(i.weight, i.status) for i in items] == [(2, "profile"), (2, "gap"), (2, "not claimable"), (1, "confirmed")]
    assert items[0].cv_phrase == "billing service in Go" and items[0].term == "Go"


def test_score_parts():
    score = score_application(JD, cv(), lint_issues=1)
    parts = {p.name: p for p in score.parts}
    assert round(parts["Evidence coverage"].points, 1) == round(50 * 3 / 7, 1)
    assert parts["Evidence coverage"].detail == "2 of 4 backed"
    # one of three proof points leads (4 of 12); one of two evidence phrases is up top (4 of 8)
    assert parts["Placement"].points == 8
    assert parts["Content quality"].points == 12
    assert parts["Keyword match"].points == 7.5
    assert score.out_of == 100
    assert len(score.uncovered) == 2


def test_legacy_posting_scores_coverage_only():
    legacy = "1. (2) Go — profile: Go production\n2. (1) Rust — GAP: none\n"
    score = score_application(legacy, cv())
    assert [p.points is None for p in score.parts] == [False, True, True, True]
    assert score.out_of == 50 and score.total == 33
