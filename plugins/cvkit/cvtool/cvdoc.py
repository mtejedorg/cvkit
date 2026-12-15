"""Read the structure of a generated Markdown document without depending on its language.

A CV is: an HTML header block, then `## ` sections. The first section is the summary, the
second is the experience, and a role starts at a line shaped `**Title | Company** *(dates, city)*`.
Section names are not used, so a Spanish CV parses the same way as an English one.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_TAG = re.compile(r"<[^>]+>")
_WORD = re.compile(r"[^\W_]+(?:['’.\-/+#][^\W_]+)*[%+#]*", re.UNICODE)
_ROLE = re.compile(r"^\*\*[^*\n]+\*\*\s*\*\([^)\n]+\)\*\s*$")
_BULLET = re.compile(r"^\s*[-*]\s+(.*)$")
_HEADER_END = re.compile(r"</div>\s*</div>")


def plain(text: str) -> str:
    """Markdown or HTML fragment as plain text."""
    text = _TAG.sub(" ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"[*_`]", "", text)


def word_count(text: str) -> int:
    return len(_WORD.findall(plain(text)))


def kind_of(filename: str) -> str | None:
    """`cv`, `letter` or `portfolio` from the file name; None for anything else."""
    name = filename.lower()
    if name.startswith("cv_"):
        return "cv"
    if name.startswith("cover_letter"):
        return "letter"
    if name.startswith("project_portfolio"):
        return "portfolio"
    return None


def body_after_header(md: str) -> str:
    """The document without its `<div class="cv-header">` block."""
    m = _HEADER_END.search(md)
    return md[m.end():] if m else md


@dataclass
class Section:
    title: str
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def bullets(self) -> list[str]:
        return [m.group(1) for line in self.lines if (m := _BULLET.match(line))]


def sections(md: str) -> list[Section]:
    out: list[Section] = []
    for line in body_after_header(md).splitlines():
        if line.startswith("## "):
            out.append(Section(line[3:].strip()))
        elif out:
            out[-1].lines.append(line)
    return out


def summary_text(md: str) -> str:
    secs = sections(md)
    return secs[0].text.strip() if secs else ""


def main_role_bullets(md: str) -> list[str]:
    """Bullets of the first role in the second section (the experience)."""
    secs = sections(md)
    if len(secs) < 2:
        return []
    bullets: list[str] = []
    in_role = False
    for line in secs[1].lines:
        if _ROLE.match(line.strip()):
            if in_role:
                break
            in_role = True
            continue
        if in_role and (m := _BULLET.match(line)):
            bullets.append(m.group(1))
    return bullets


def top_text(md: str) -> str:
    """Summary plus the main role block: what a reader meets first."""
    secs = sections(md)
    if not secs:
        return ""
    parts = [secs[0].text]
    if len(secs) > 1:
        seen_role = False
        for line in secs[1].lines:
            if _ROLE.match(line.strip()):
                if seen_role:
                    break
                seen_role = True
            parts.append(line)
    return "\n".join(parts)


def skills_rows(md: str) -> int:
    """Largest number of `**Label:** items` rows in any one section (the skills block)."""
    best = 0
    for sec in sections(md):
        rows = sum(1 for line in sec.lines if re.match(r"^\*\*[^*\n]+:\*\*\s+\S", line))
        best = max(best, rows)
    return best
