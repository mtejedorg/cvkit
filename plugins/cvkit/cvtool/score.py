"""Score an application from its saved posting (`JD.md`) and its CV, with no judgement involved.

`JD.md` holds the ranked must-haves from Phase 1, one numbered line each:

    1. (2) Strong C# — profile: C# production — cv: "Unity and C# client engineer" — term: "C#"
    5. (2) Mobile networking — confirmed: built the poster cache — cv: "poster cache"
    11. (2) Shipped phone games — not claimable: no phone game shipped
    14. (1) Photon Quantum — GAP: not recorded

`(2)` is a must-have, `(1)` a preference. The status after the dash is `profile` (backed at
production or working depth), `confirmed` (the user confirmed it in this run), `GAP` or
`not claimable`. `cv:` quotes the exact CV words that show the evidence; `term:` is the
posting's own wording. A line `Proof points: "a"; "b"; "c"` names the three leading proof
points by a phrase each.

The four parts follow `03-pdf-compilation-and-verification.md`: evidence coverage 50,
placement 20, content 15, keywords 15. A part the file gives no data for is reported as
not computed, and the total says out of how many points it was computed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from cvtool import cvdoc

_ITEM = re.compile(r"^\s*\d+\.\s*\((?P<weight>[12])\)\s*(?P<rest>.+)$")
_STATUS = re.compile(r"^(?P<status>profile|confirmed|gap|not claimable)\b", re.IGNORECASE)
_QUOTED = re.compile(r'"([^"]+)"')
_SPLIT = re.compile(r"\s+[—–-]{1,2}\s+")


@dataclass
class MustHave:
    weight: int
    text: str
    status: str  # profile | confirmed | gap | not claimable
    cv_phrase: str | None = None
    term: str | None = None

    @property
    def backed(self) -> bool:
        return self.status in ("profile", "confirmed")


@dataclass
class Part:
    name: str
    points: float | None  # None: not computed
    maximum: int
    detail: str = ""


@dataclass
class Score:
    parts: list[Part] = field(default_factory=list)
    uncovered: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return round(sum(p.points for p in self.parts if p.points is not None))

    @property
    def out_of(self) -> int:
        return sum(p.maximum for p in self.parts if p.points is not None)

    @property
    def coverage(self) -> str:
        part = self.parts[0] if self.parts else None
        return part.detail if part else ""


def parse_must_haves(jd_text: str) -> list[MustHave]:
    items: list[MustHave] = []
    for line in jd_text.splitlines():
        m = _ITEM.match(line)
        if not m:
            continue
        fields = _SPLIT.split(m.group("rest"))
        item = MustHave(int(m.group("weight")), fields[0].strip(), "gap")
        for part in fields[1:]:
            part = part.strip()
            low = part.lower()
            if low.startswith("cv:"):
                q = _QUOTED.search(part)
                item.cv_phrase = q.group(1) if q else part[3:].strip() or None
            elif low.startswith("term:"):
                q = _QUOTED.search(part)
                item.term = q.group(1) if q else part[5:].strip() or None
            elif s := _STATUS.match(part):
                status = s.group("status").lower()
                # "GAP, Not claimable: ..." is settled as not claimable
                item.status = "not claimable" if "not claimable" in low else status
        items.append(item)
    return items


def parse_proof_points(jd_text: str) -> list[str]:
    for line in jd_text.splitlines():
        if line.lower().lstrip("-* ").startswith("proof points:"):
            return _QUOTED.findall(line)
    return []


def _has(text: str, phrase: str) -> bool:
    norm = lambda s: " ".join(cvdoc.plain(s).lower().split())  # noqa: E731
    return norm(phrase) in norm(text)


def score_application(jd_text: str, cv_md: str, lint_issues: int | None = None) -> Score:
    result = Score()
    items = parse_must_haves(jd_text)
    if not items:
        result.notes.append("no must-have lines found in JD.md (expected `N. (2) requirement — profile: ...`)")
        return result

    total_weight = sum(i.weight for i in items)
    backed = [i for i in items if i.backed]
    with_phrase = [i for i in backed if i.cv_phrase]

    # Evidence coverage (50): backed, and shown in the CV when a cv: phrase is given
    earned = 0
    for item in items:
        shown = item.backed and (item.cv_phrase is None or _has(cv_md, item.cv_phrase))
        if shown:
            earned += item.weight
        else:
            reason = item.status if not item.backed else "backed, but the cv: phrase is not in the CV"
            result.uncovered.append(f"{item.text} ({reason})")
    covered = sum(1 for i in items if i.backed and (i.cv_phrase is None or _has(cv_md, i.cv_phrase)))
    result.parts.append(Part("Evidence coverage", 50 * earned / total_weight, 50, f"{covered} of {len(items)} backed"))
    if len(with_phrase) < len(backed):
        result.notes.append(
            f"{len(backed) - len(with_phrase)} backed must-have(s) have no cv: phrase, so they count on the status alone"
        )

    # Placement (20): proof points in the summary or bullets 1-3 (12); backed evidence up top (8)
    proofs = parse_proof_points(jd_text)
    top = cvdoc.top_text(cv_md)
    if proofs and with_phrase:
        lead = cvdoc.summary_text(cv_md) + "\n" + "\n".join(cvdoc.main_role_bullets(cv_md)[:3])
        proof_hits = sum(1 for p in proofs[:3] if _has(lead, p))
        up_top = sum(1 for i in with_phrase if _has(top, i.cv_phrase))
        points = 12 * proof_hits / min(3, len(proofs)) + 8 * up_top / len(with_phrase)
        detail = f"{proof_hits} of {min(3, len(proofs))} proof points lead; {up_top} of {len(with_phrase)} evidence phrases in the summary or main role"
        result.parts.append(Part("Placement", points, 20, detail))
    else:
        result.parts.append(Part("Placement", None, 20, "needs a `Proof points:` line and cv: phrases in JD.md"))

    # Content quality (15): three points off per lint issue
    if lint_issues is None:
        result.parts.append(Part("Content quality", None, 15, "lint not run"))
    else:
        result.parts.append(Part("Content quality", max(0, 15 - 3 * lint_issues), 15, f"{lint_issues} lint issue(s)"))

    # Keyword match (15): the posting's wording appears for the items the profile backs
    with_term = [i for i in backed if i.term]
    if with_term:
        hits = sum(1 for i in with_term if _has(cv_md, i.term))
        result.parts.append(Part("Keyword match", 15 * hits / len(with_term), 15, f"{hits} of {len(with_term)} posting terms in the CV"))
    else:
        result.parts.append(Part("Keyword match", None, 15, "no term: fields in JD.md"))
    return result


def score_folder(folder: Path) -> Score:
    """Score the application in `folder` from its JD.md, its CV and the lint result."""
    from cvtool.lint import lint_folder

    folder = Path(folder)
    jd_path = folder / "JD.md"
    if not jd_path.is_file():
        raise FileNotFoundError(f"no JD.md in {folder}")
    cvs = sorted(p for p in folder.glob("*.md") if cvdoc.kind_of(p.name) == "cv")
    if not cvs:
        raise FileNotFoundError(f"no CV_*.md in {folder}")
    lint = lint_folder(folder)
    issues = sum(len(v) for name, v in lint.items() if cvdoc.kind_of(name) in ("cv", "letter"))
    return score_application(jd_path.read_text(encoding="utf-8"), cvs[0].read_text(encoding="utf-8"), issues)
