import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugins/cvkit/skills/footprint/scripts/footprint.py"
spec = importlib.util.spec_from_file_location("footprint", SCRIPT)
footprint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(footprint)


def test_a_refusal_is_never_reported_as_absent():
    for code in (0, 403, 429, 500):
        assert footprint.read("json", "somehandle", code, "")[0] == "unknown"
    assert footprint.read("json", "somehandle", 404, "")[0] == "absent"


def test_a_page_that_answers_for_anything_needs_a_telling_title():
    assert footprint.read("title:Twitch", "somehandle", 200, "<title>Twitch</title>")[0] == "unknown"
    state, shows = footprint.read("title:Twitch", "somehandle", 200, "<title>SomeHandle - Twitch</title>")
    assert (state, shows) == ("found", "SomeHandle")


def test_empty_list_means_no_account():
    assert footprint.read("json-list", "somehandle", 200, "[]")[0] == "absent"


def test_diff_lists_only_what_changed():
    old = {"results": {"a": {"state": "found", "shows": "Alex Rivera"}, "b": {"state": "absent", "shows": ""}}}
    new = {"results": {"a": {"state": "found", "shows": "SomeHandle"}, "b": {"state": "absent", "shows": ""}}}
    assert footprint.diff(old, new) == ["a: found Alex Rivera -> found SomeHandle"]


def test_links_page_covers_each_datum_and_escapes_it():
    identity = {"names": ["Alex <Rivera>"], "emails": ["alex@example.com"],
                "phones": ["+34 600 11 22 33"], "handles": ["somehandle"]}
    page = footprint.links_page(identity)
    assert "Alex &lt;Rivera&gt;" in page and "Alex <Rivera>" not in page
    assert "alex%40example.com" in page
    assert "600112233" in page and "600 112 233" in footprint.html.unescape(page)
    assert "somehandle" in page


def test_an_empty_identity_still_gives_the_removal_links():
    assert footprint.searches({}) == []
    assert "haveibeenpwned.com" in footprint.links_page({})
