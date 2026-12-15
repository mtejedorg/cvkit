from pathlib import Path

import fitz
import pytest

from cvtool import compile as compile_mod
from cvtool.compile import (
    FONTS_DIR,
    build_html,
    compile_markdown,
    document_author,
    document_title,
    find_edge,
    set_pdf_metadata,
)

FIXTURES = Path(__file__).parent / "fixtures"
LONG_CV = FIXTURES / "long_cv.md"
SHORT_LETTER = FIXTURES / "short_letter.md"


def _edge_available() -> bool:
    try:
        find_edge()
        return True
    except SystemExit:
        return False


needs_edge = pytest.mark.skipif(not _edge_available(), reason="Microsoft Edge not installed")


def test_compile_folder_skips_the_saved_posting(tmp_path, monkeypatch):
    (tmp_path / "JD.md").write_text("# Acme: Engineer\n", encoding="utf-8")
    (tmp_path / "JD_2026-10-26.md").write_text("# Acme: Engineer (old)\n", encoding="utf-8")
    (tmp_path / "CV.md").write_text("# Alex Rivera\n", encoding="utf-8")
    seen = []
    monkeypatch.setattr(compile_mod, "compile_markdown", lambda md, pdf, **kw: seen.append(md.name) or pdf)
    compile_mod.compile_folder(tmp_path, edge_path="edge")
    assert seen == ["CV.md"]


def test_compile_folder_skips_every_named_record(tmp_path, monkeypatch):
    for name in ("PANEL_2026-10-28.md", "README.md", "readme-old.md", "JD.md"):
        (tmp_path / name).write_text("# note", encoding="utf-8")
    # names that only start with the same letters are documents
    for name in ("CV_Alex_Rivera.md", "Panelist_Bio.md", "Cover_Letter_Alex_Rivera.md"):
        (tmp_path / name).write_text("# Alex Rivera", encoding="utf-8")
    seen = []
    monkeypatch.setattr(compile_mod, "compile_markdown", lambda md, pdf, **kw: seen.append(md.name) or pdf)
    compile_mod.compile_folder(tmp_path, edge_path="edge")
    assert set(seen) == {"CV_Alex_Rivera.md", "Cover_Letter_Alex_Rivera.md", "Panelist_Bio.md"}


def test_build_html_links_bare_addresses():
    md = (
        '<p class="cv-contact">alex.rivera@example.com · github.com/alexrivera · '
        "linkedin.com/in/alex-rivera</p>\n\n"
        "Built tools in Node.js, e.g. a CLI. See [the demo](https://example.com/demo)."
    )
    html = build_html(md)
    assert '<a href="mailto:alex.rivera@example.com">alex.rivera@example.com</a>' in html
    assert '<a href="https://github.com/alexrivera">github.com/alexrivera</a>' in html
    assert '<a href="https://linkedin.com/in/alex-rivera">linkedin.com/in/alex-rivera</a>' in html
    assert "Node.js" in html and 'href="https://Node.js"' not in html
    assert html.count('href="https://example.com/demo"') == 1


def test_build_html_uses_a4_page_rule():
    html = build_html(LONG_CV.read_text(encoding="utf-8"))
    assert "size: A4" in html
    assert "page_height" not in html
    assert "<h1>Alex Rivera</h1>" in html


def test_build_html_keeps_private_spans_by_default():
    html = build_html(SHORT_LETTER.read_text(encoding="utf-8"))
    assert "+1 (555) 010-0142" in html


def test_build_html_public_strips_private_spans_and_separators():
    html = build_html(SHORT_LETTER.read_text(encoding="utf-8"), public=True)
    assert "010-0142" not in html
    assert "class=\"private\"" not in html
    assert "· ·" not in html
    assert "alex.rivera@example.com</a> ·&nbsp;<a href=\"https://linkedin.com/in/alexrivera\">" in html


def test_build_html_wraps_role_lines_in_cv_role_rows():
    html = build_html(LONG_CV.read_text(encoding="utf-8"))
    assert 'class="cv-role"' in html
    assert 'class="cv-role-dates"' in html
    assert "2021 – Present, Austin, TX" in html


def test_label_rows_before_a_role_line_are_not_swallowed():
    md = (
        "## Skills\n\n**Languages:** Go, Python\n\n**Tools:** Git\n\n## Education\n\n"
        "**B.S. in Computer Science | Example State University** *(2011 – 2015, Austin, TX)*\n\nCapstone: a key-value store.\n"
    )
    html = build_html(md)
    assert html.count('class="cv-role"') == 1
    assert "<p><strong>Languages:</strong> Go, Python</p>" in html
    assert "<p><strong>Tools:</strong> Git</p>" in html
    assert '<span class="cv-role-dates">2011 – 2015, Austin, TX</span>' in html


def test_build_html_sets_language_and_title():
    html = build_html("# Alex Rivera\n", lang="es", title="CV Alex Rivera")
    assert '<html lang="es">' in html
    assert "<title>CV Alex Rivera</title>" in html
    assert '<html lang="en">' in build_html("# Alex Rivera\n")


def test_build_html_uses_the_shipped_fonts_and_no_web_fonts():
    html = build_html("# Alex Rivera\n")
    assert "fonts.googleapis.com" not in html and "fonts.gstatic.com" not in html
    for weight in ("Regular", "SemiBold", "Bold"):
        assert (FONTS_DIR / f"Inter-{weight}.woff2").is_file()
        assert f"{FONTS_DIR.resolve().as_uri()}/Inter-{weight}.woff2" in html
    assert (FONTS_DIR / "OFL.txt").is_file()


def test_contact_separators_stay_with_the_next_item():
    md = '<p class="cv-contact">Austin, TX · alex.rivera@example.com · <span class="private">+1 (555) 010-0142 · </span>github.com/alexrivera</p>'
    html = build_html(md)
    contact = html[html.index('<p class="cv-contact">') :]
    contact = contact[: contact.index("</p>")]
    assert " · " not in contact and "· " not in contact
    assert contact.count(" ·&nbsp;") == 3
    public = build_html(md, public=True)
    assert "Austin, TX ·&nbsp;<a href=\"mailto:" in public and "010-0142" not in public


def test_separators_outside_the_contact_line_are_untouched():
    html = build_html("**Languages:** Go · Python · SQL\n")
    assert "Go · Python · SQL" in html


def test_document_title_and_author():
    assert document_title(Path("CV_Alex_Rivera.md")) == "CV Alex Rivera"
    assert document_title(Path("Cover_Letter_Alex_Rivera.md")) == "Cover Letter Alex Rivera"
    assert document_author(build_html(LONG_CV.read_text(encoding="utf-8"))) == "Alex Rivera"
    assert document_author("<p>no heading</p>") == ""


def test_set_pdf_metadata_writes_title_and_author(tmp_path: Path):
    pdf = tmp_path / "doc.pdf"
    with fitz.open() as doc:
        doc.new_page()
        doc.set_metadata({"title": "doc.html"})
        doc.save(pdf)
    set_pdf_metadata(pdf, title="CV Alex Rivera", author="Alex Rivera")
    with fitz.open(pdf) as doc:
        assert doc.metadata["title"] == "CV Alex Rivera"
        assert doc.metadata["author"] == "Alex Rivera"
        assert doc.page_count == 1
    assert [p.name for p in tmp_path.iterdir()] == ["doc.pdf"]


@needs_edge
def test_pdf_has_metadata_language_and_embedded_fonts(tmp_path: Path):
    md = tmp_path / "CV_Alex_Rivera.md"
    md.write_text(LONG_CV.read_text(encoding="utf-8"), encoding="utf-8")
    pdf = compile_markdown(md, tmp_path / "CV_Alex_Rivera.pdf", lang="es")
    with fitz.open(pdf) as doc:
        assert doc.metadata["title"] == "CV Alex Rivera"
        assert doc.metadata["author"] == "Alex Rivera"
        assert doc.xref_get_key(doc.pdf_catalog(), "Lang") == ("string", "es")
        fonts = {f[2]: f[3] for f in doc.get_page_fonts(0)}
        assert "Type3" not in fonts, fonts
        assert any("Inter" in name for name in fonts.values()), fonts


@needs_edge
def test_long_fixture_paginates_without_splitting_a_role_heading(tmp_path: Path):
    pdf = compile_markdown(LONG_CV, tmp_path / "long.pdf")
    doc = fitz.open(pdf)
    assert doc.page_count >= 2
    assert abs(doc[0].rect.width - 595) < 2 and abs(doc[0].rect.height - 842) < 2
    for page in doc:
        blocks = [b[4].strip() for b in page.get_text("blocks") if b[4].strip()]
        last = blocks[-1]
        # A role line ends with a closing parenthesis of its dates; it must not be the last block on a page.
        assert not (last.endswith(")") and "|" in last), f"role heading orphaned at page end: {last!r}"
    doc.close()


@needs_edge
def test_short_letter_is_one_page(tmp_path: Path):
    pdf = compile_markdown(SHORT_LETTER, tmp_path / "letter.pdf")
    doc = fitz.open(pdf)
    assert doc.page_count == 1
    doc.close()


@needs_edge
def test_missing_photo_does_not_fail_compile(tmp_path: Path):
    md = tmp_path / "photo.md"
    md.write_text(
        LONG_CV.read_text(encoding="utf-8").replace(
            "  </div>\n</div>",
            '  </div>\n  <img src="file:///C:/nope/missing.jpg" class="profile-photo" />\n</div>',
            1,
        ),
        encoding="utf-8",
    )
    pdf = compile_markdown(md, tmp_path / "photo.pdf")
    assert pdf.exists()


@needs_edge
def test_public_pdf_has_no_phone(tmp_path: Path):
    pdf = compile_markdown(SHORT_LETTER, tmp_path / "letter.pdf", public=True)
    text = fitz.open(pdf)[0].get_text()
    assert "010-0142" not in text
    assert "alex.rivera@example.com" in text


def test_compile_folder_writes_one_pdf_per_markdown_in_both_modes(tmp_path: Path, monkeypatch):
    import cvtool.compile as compile_module
    calls = []
    monkeypatch.setattr(compile_module, "compile_markdown",
                        lambda md, pdf, **kw: (calls.append((pdf.name, kw["public"])), pdf.write_bytes(b"%PDF"))[1])
    (tmp_path / "CV_Alex_Rivera.md").write_text("# CV", encoding="utf-8")
    compile_module.compile_folder(tmp_path, edge_path="edge")
    compile_module.compile_folder(tmp_path, public=True, edge_path="edge")
    assert calls == [("CV_Alex_Rivera.pdf", False), ("CV_Alex_Rivera.pdf", True)]
    assert sorted(p.name for p in tmp_path.glob("*.pdf")) == ["CV_Alex_Rivera.pdf"]
