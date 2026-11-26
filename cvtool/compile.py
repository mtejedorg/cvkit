"""Markdown -> HTML (A4 template) -> PDF through headless Microsoft Edge.

Pages are real A4 pages with print margins; CSS break rules keep a role title
with its first bullets. `public=True` strips every `<span class="private">`
(the phone number, by convention) so one Markdown source yields both the PDF
you send to a recruiter and the one you can put on a website.
"""

from __future__ import annotations

import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import markdown

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
HTML_TEMPLATE = TEMPLATES_DIR / "cv_a4.html"
CSS_TEMPLATE = TEMPLATES_DIR / "cv_a4.css"

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/microsoft-edge",
    "/usr/bin/microsoft-edge-stable",
]

_PRIVATE_SPAN = re.compile(r'<span class="private">.*?</span>', re.DOTALL)
# A role line is one paragraph: "**Title | Company** *(dates, city)*". The title must not
# cross a paragraph boundary, otherwise a "**Label:** items" row before it gets swallowed.
_ROLE_LINE = re.compile(
    r"<p><strong>(?P<title>[^\n]+?)</strong>(?P<rest>[^<\n]*?)<em>\((?P<dates>[^)\n]+?)\)</em>\s*</p>"
)
_LOCAL_IMG = re.compile(r'<img[^>]*src="file:///(?P<path>[^"]+)"[^>]*>')
# Bare emails and web addresses in text become links, so the PDF is clickable without
# Markdown link syntax. Only common TLDs, so "Node.js" or "e.g." never turn into links.
_TAG_OR_TEXT = re.compile(r"(<[^>]+>)")
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_WEB = re.compile(
    r"\b(?:https?://)?(?:[a-z0-9-]+\.)+(?:com|io|es|net|org|dev|app|de|eu|co\.uk)\b(?:/[^\s<>·|,;)\]]*[^\s<>·|,;)\].])?",
    re.IGNORECASE,
)


def find_edge() -> str:
    candidates = [os.environ.get("EDGE_PATH"), *EDGE_CANDIDATES]
    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate
    raise SystemExit("Microsoft Edge not found. Set EDGE_PATH to your msedge executable.")


def _strip_private(html: str) -> str:
    html = _PRIVATE_SPAN.sub("", html)
    html = re.sub(r"(\s*[·|]\s*){2,}", lambda m: f" {m.group(0).strip()[0]} ", html)
    html = re.sub(r'(class="cv-contact">)\s*[·|]\s*', r"\1", html)
    html = re.sub(r"\s*[·|]\s*(</p>)", r"\1", html)
    return html


def _wrap_roles(html: str) -> str:
    def repl(m: re.Match[str]) -> str:
        title = m.group("title") + m.group("rest").rstrip()
        return (
            '<div class="cv-role"><span class="cv-role-title"><strong>'
            f'{title}</strong></span><span class="cv-role-dates">{m.group("dates")}</span></div>'
        )

    return _ROLE_LINE.sub(repl, html)


def _link_text(text: str) -> str:
    def web(m: re.Match[str]) -> str:
        url = m.group(0)
        href = url if url.lower().startswith("http") else "https://" + url
        return f'<a href="{href}">{url}</a>'

    out, last = [], 0
    for m in _EMAIL.finditer(text):
        out.append(_WEB.sub(web, text[last:m.start()]))
        out.append(f'<a href="mailto:{m.group(0)}">{m.group(0)}</a>')
        last = m.end()
    out.append(_WEB.sub(web, text[last:]))
    return "".join(out)


def _autolink(html: str) -> str:
    """Link bare emails and web addresses outside existing links and tag attributes."""
    parts, in_link = [], 0
    for chunk in _TAG_OR_TEXT.split(html):
        if chunk.startswith("<"):
            if re.match(r"<a[\s>]", chunk, re.IGNORECASE):
                in_link += 1
            elif chunk.lower().startswith("</a"):
                in_link = max(0, in_link - 1)
            parts.append(chunk)
        else:
            parts.append(chunk if in_link else _link_text(chunk))
    return "".join(parts)


def build_html(md_text: str, *, public: bool = False) -> str:
    body = markdown.markdown(md_text, extensions=["extra", "sane_lists"])
    body = _autolink(_wrap_roles(body))
    if public:
        body = _strip_private(body)
    css = CSS_TEMPLATE.read_text(encoding="utf-8")
    skeleton = HTML_TEMPLATE.read_text(encoding="utf-8")
    return skeleton.replace("{css}", css).replace("{content}", body)


def _drop_missing_images(html: str) -> str:
    def repl(m: re.Match[str]) -> str:
        raw = m.group("path").replace("%20", " ")
        if os.path.exists(raw) or os.path.exists("/" + raw):
            return m.group(0)
        print(f"  Warning: image not found, omitted: {raw}", file=sys.stderr)
        return ""

    return _LOCAL_IMG.sub(repl, html)


def compile_markdown(md_path: Path, pdf_path: Path, *, public: bool = False, edge_path: str | None = None) -> Path:
    md_path, pdf_path = Path(md_path), Path(pdf_path)
    edge_path = edge_path or find_edge()
    html = _drop_missing_images(build_html(md_path.read_text(encoding="utf-8"), public=public))

    html_path = pdf_path.with_suffix(".html")
    html_path.write_text(html, encoding="utf-8")
    # an old PDF would satisfy the wait below before Edge writes the new one and could
    # be left in place silently, so remove it first: no file means the compile failed
    if pdf_path.exists():
        pdf_path.unlink()
    # one Edge profile per run, so compiles running in parallel do not lock each other out
    profile_dir = tempfile.mkdtemp(prefix="edge_headless_pdf_")
    cmd = [
        edge_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--user-data-dir={profile_dir}",
        f"--print-to-pdf={pdf_path.resolve()}",
        pathlib.Path(html_path).resolve().as_uri(),
    ]
    try:
        subprocess.run(cmd, check=True, timeout=45, capture_output=True)
        # Edge can return before the PDF is written, and deleting the HTML or the profile
        # now would cut it short, so wait for the file before cleaning up
        for _ in range(60):
            if pdf_path.exists():
                time.sleep(0.3)
                break
            time.sleep(0.25)
    finally:
        if html_path.exists():
            html_path.unlink()
        shutil.rmtree(profile_dir, ignore_errors=True)
    if not pdf_path.exists():
        raise RuntimeError(f"Edge produced no PDF for {md_path}")
    return pdf_path


# Markdown files that live in an application folder but are records, not documents to send.
# Each name also covers dated or numbered copies: JD_2026-10-26.md, PANEL_2026-10-28.md.
NOT_DOCUMENTS = ("jd", "panel", "readme")


def is_record(filename: str) -> bool:
    """True for a saved posting, a panel report or a folder note: never compiled to PDF."""
    stem = Path(filename).stem.lower()
    return any(stem == name or stem.startswith((name + "_", name + "-", name + " ")) for name in NOT_DOCUMENTS)


def compile_folder(folder: Path, *, force: bool = False, public: bool = False, edge_path: str | None = None) -> list[Path]:
    folder = Path(folder)
    edge_path = edge_path or find_edge()
    outputs: list[Path] = []
    for md_path in sorted(folder.glob("*.md")):
        if is_record(md_path.name):
            continue
        suffix = "_public.pdf" if public else ".pdf"
        pdf_path = md_path.with_name(md_path.stem + suffix)
        if not force and pdf_path.exists() and pdf_path.stat().st_mtime >= md_path.stat().st_mtime:
            continue
        compile_markdown(md_path, pdf_path, public=public, edge_path=edge_path)
        outputs.append(pdf_path)
        print(f"Compiled: {pdf_path}")
    return outputs
