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


def test_phone_spellings_and_name_pairing():
    forms = footprint.phone_forms("+34 600 11 22 33")
    for form in ["600112233", "600 112 233", "600 11 22 33", "600.112.233", "+34 600 112 233", "0034600112233"]:
        assert form in forms
    queries = footprint.searches({"names": ["Alex Rivera"], "phones": ["+34 600 11 22 33"]})
    phone_queries = [q for group, q in queries if group == "Phone"]
    assert all(q.count(" OR ") <= 3 for q in phone_queries)
    assert any("filetype:pdf" in q for q in phone_queries)
    assert ("Phone and name", '"Alex Rivera" ("+34 600 11 22 33" OR "600112233")') in queries


def test_phone_checks_only_when_a_phone_is_given():
    assert "Bizum" in footprint.links_page({"phones": ["+34 600 11 22 33"]})
    assert "Bizum" not in footprint.links_page({"names": ["Alex Rivera"]})
