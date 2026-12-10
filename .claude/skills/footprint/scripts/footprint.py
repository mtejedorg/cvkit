#!/usr/bin/env python3
"""Check where a handle of yours exists publicly. Stdlib only, no logins.

    python footprint.py scan HANDLE --out scan.json
    python footprint.py diff old.json new.json

Every probe answers `found`, `absent` or `unknown`. A refusal, a timeout or a page
that cannot be told apart is `unknown`, never `absent`.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

AGENT = "footprint-check"

# name, URL, how to read a 200 answer
PROBES = [
    ("github", "https://api.github.com/users/{h}", "json"),
    ("gitlab", "https://gitlab.com/api/v4/users?username={h}", "json-list"),
    ("huggingface", "https://huggingface.co/api/users/{h}/overview", "json"),
    ("npm", "https://registry.npmjs.org/{h}", "json"),
    ("pypi", "https://pypi.org/pypi/{h}/json", "json"),
    ("steam", "https://steamcommunity.com/id/{h}?xml=1", "steam"),
    ("youtube", "https://www.youtube.com/@{h}", "title:YouTube"),
    ("twitch", "https://www.twitch.tv/{h}", "title:Twitch"),
    ("deviantart", "https://www.deviantart.com/{h}", "title:DeviantArt"),
    ("sketchfab", "https://sketchfab.com/{h}", "title:Sketchfab"),
    ("telegram", "https://t.me/{h}", "telegram"),
    ("domain .com", "https://rdap.verisign.com/com/v1/domain/{h}.com", "domain"),
    ("domain .dev", "https://pubapi.registry.google/rdap/domain/{h}.dev", "domain"),
]


def title_of(body: str) -> str:
    match = re.search(r"<title[^>]*>([^<]*)", body, re.IGNORECASE)
    return " ".join(match.group(1).split()) if match else ""


def read(kind: str, handle: str, code: int, body: str) -> tuple[str, str]:
    """(state, what the page shows) for one answer."""
    if code == 404:
        return "absent", ""
    if code != 200:
        return "unknown", f"HTTP {code}"
    if kind == "domain":
        return "found", "registered"
    if kind in ("json", "json-list"):
        try:
            data = json.loads(body)
        except ValueError:
            return "unknown", "not JSON"
        if kind == "json-list":
            if not data:
                return "absent", ""
            data = data[0]
        shown = data.get("name") or data.get("fullname") or (data.get("info") or {}).get("name") or ""
        return "found", str(shown)
    if kind == "steam":
        if "<steamID64>" not in body:
            return ("absent", "") if "<error>" in body else ("unknown", "unreadable")
        name = re.search(r"<steamID><!\[CDATA\[(.*?)\]\]>", body, re.DOTALL)
        privacy = re.search(r"<privacyState>(\w+)<", body)
        return "found", " ".join(filter(None, [name and name.group(1), privacy and f"({privacy.group(1)})"]))
    if kind == "telegram":
        shown = re.search(r'class="tgme_page_title"[^>]*>\s*<span[^>]*>([^<]*)', body)
        return ("found", shown.group(1)) if shown else ("absent", "")
    # title: the site answers 200 for anything, so only a title naming something counts
    site = kind.split(":", 1)[1]
    title = title_of(body)
    shown = re.sub(rf"\s*[-|–]\s*{site}.*$", "", title, flags=re.IGNORECASE).strip()
    if shown and shown.lower() != site.lower():
        return "found", shown
    return "unknown", "page gives no title to go by"


def fetch(url: str) -> tuple[int, str]:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Language": "en"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.read(2_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, ""
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, ""


def scan(handle: str) -> dict:
    results = {}
    for name, template, kind in PROBES:
        url = template.format(h=urllib.parse.quote(handle, safe=""))
        state, shows = read(kind, handle, *fetch(url))
        results[name] = {"state": state, "shows": shows, "url": url}
    return {"handle": handle, "date": datetime.date.today().isoformat(), "results": results}


def diff(old: dict, new: dict) -> list[str]:
    changes = []
    for name, now in new["results"].items():
        before = old["results"].get(name, {})
        was, is_now = (before.get("state"), before.get("shows")), (now["state"], now["shows"])
        if was != is_now:
            changes.append(f"{name}: {was[0]} {was[1] or ''} -> {is_now[0]} {is_now[1] or ''}".strip())
    return changes


def main() -> None:
    parser = argparse.ArgumentParser(prog="footprint.py")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("scan")
    p.add_argument("handle")
    p.add_argument("--out")
    p = sub.add_parser("diff")
    p.add_argument("old")
    p.add_argument("new")
    args = parser.parse_args()

    if args.command == "diff":
        loaded = [json.load(open(path, encoding="utf-8")) for path in (args.old, args.new)]
        print("\n".join(diff(*loaded)) or "no changes")
        return
    report = scan(args.handle)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1, ensure_ascii=False)
    for name, result in report["results"].items():
        print(f"{result['state']:8} {name:12} {result['shows']}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
