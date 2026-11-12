"""Mechanical checks on generated Markdown: the length budget and the wording rules.

These are the rules of `01-structure-and-style.md` section B and `02-humanization-checklist.md`
that a script can decide. Judgement calls (is this bullet specific enough?) stay with the reviewer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from cvtool import cvdoc


@dataclass(frozen=True)
class Budget:
    summary_min: int = 50
    summary_max: int = 70
    main_role_bullets_max: int = 7
    bullet_words_max: int = 35
    skills_rows_max: int = 7
    letter_words_max: int = 380  # everything after the header, subject and sign-off included
    percentages_max: int = 2
    em_dashes_max: int = 2
    connectors_max: int = 1


BANNED = [
    "proven track record", "extensive background", "delve", "testament", "orchestrated",
    "aligns perfectly", "leverage", "leveraging", "leveraged", "seamless", "seamlessly",
    "robust solution", "cutting-edge", "in today's fast-paced world", "passionate about",
    "results-driven", "dynamic professional", "synergy", "game-changer", "unlock the potential",
    "pioneering", "spearheaded", "utilize", "utilized", "utilizing", "best-in-class",
    "world-class", "state-of-the-art", "visionary", "truly", "incredibly",
]
CONNECTORS = ["moreover", "furthermore", "additionally", "in addition"]
META = ["tailored for", "customized for", "customised for"]


def _find_phrases(text: str, phrases: list[str]) -> list[str]:
    low = text.lower()
    return [p for p in phrases if re.search(r"(?<![\w-])" + re.escape(p) + r"(?![\w-])", low)]


def _lists_without_blank_line(md: str) -> int:
    count, prev = 0, ""
    for line in md.splitlines():
        is_item = bool(re.match(r"^\s*[-*]\s+\S", line))
        prev_is_item = bool(re.match(r"^\s*[-*]\s+\S", prev))
        if is_item and prev.strip() and not prev_is_item and not prev.lstrip().startswith("#"):
            count += 1
        prev = line
    return count


def lint_text(md: str, kind: str, budget: Budget = Budget()) -> list[str]:
    """Return the issues found in one document. `kind` is `cv`, `letter` or `portfolio`."""
    issues: list[str] = []
    body = cvdoc.body_after_header(md)
    text = cvdoc.plain(body)

    if kind == "cv":
        words = cvdoc.word_count(cvdoc.summary_text(md))
        if not budget.summary_min <= words <= budget.summary_max:
            issues.append(f"summary has {words} words; budget is {budget.summary_min}-{budget.summary_max}")
        bullets = cvdoc.main_role_bullets(md)
        if len(bullets) > budget.main_role_bullets_max:
            issues.append(f"main role has {len(bullets)} bullets; budget is {budget.main_role_bullets_max}")
        rows = cvdoc.skills_rows(md)
        if rows > budget.skills_rows_max:
            issues.append(f"skills block has {rows} rows; budget is {budget.skills_rows_max}")
        percentages = len(re.findall(r"\d\s?%", text))
        if percentages > budget.percentages_max:
            issues.append(f"{percentages} percentages; budget is {budget.percentages_max}")

    if kind == "cv":
        for sec in cvdoc.sections(md):
            for bullet in sec.bullets:
                words = cvdoc.word_count(bullet)
                if words > budget.bullet_words_max:
                    issues.append(f"bullet has {words} words (max {budget.bullet_words_max}): {cvdoc.plain(bullet)[:60]}...")

    if kind == "letter":
        words = cvdoc.word_count(body)
        if words > budget.letter_words_max:
            issues.append(f"letter has {words} words; budget is {budget.letter_words_max}")

    for phrase in _find_phrases(text, BANNED):
        issues.append(f"banned phrase: {phrase!r}")
    for phrase in _find_phrases(text, META):
        issues.append(f"meta text: {phrase!r}")
    connectors = sum(len(re.findall(r"\b" + re.escape(c) + r"\b", text.lower())) for c in CONNECTORS)
    if connectors > budget.connectors_max:
        issues.append(f"{connectors} stock connectors (moreover, furthermore...); max {budget.connectors_max}")
    dashes = text.count("—")
    if dashes > budget.em_dashes_max:
        issues.append(f"{dashes} em-dashes; max {budget.em_dashes_max}")
    missing = _lists_without_blank_line(body)
    if missing:
        issues.append(f"{missing} list(s) without a blank line before them; they render as one paragraph")
    return issues


def lint_file(path: Path, budget: Budget = Budget()) -> list[str] | None:
    """Issues for one file, or None when the file is not a CV, letter or portfolio."""
    path = Path(path)
    kind = cvdoc.kind_of(path.name)
    if kind is None:
        return None
    return lint_text(path.read_text(encoding="utf-8"), kind, budget)


def lint_folder(folder: Path, budget: Budget = Budget()) -> dict[str, list[str]]:
    """Map of file name to issues for every CV, letter and portfolio in the folder."""
    results: dict[str, list[str]] = {}
    for md_path in sorted(Path(folder).glob("*.md")):
        issues = lint_file(md_path, budget)
        if issues is not None:
            results[md_path.name] = issues
    return results
