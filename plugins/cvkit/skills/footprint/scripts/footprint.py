#!/usr/bin/env python3
"""Check where a handle of yours exists publicly. Stdlib only, no logins.

    python footprint.py scan HANDLE --out scan.json
    python footprint.py diff old.json new.json
    python footprint.py links identity.json --out links.html

`links` writes a local page of ready-made searches for real-world data (name, email,
phone). It sends nothing: the user opens each link. identity.json is
{"names": [], "emails": [], "phones": [], "handles": []}.

Every probe answers `found`, `absent` or `unknown`. A refusal, a timeout or a page
that cannot be told apart is `unknown`, never `absent`.
"""
from __future__ import annotations

import argparse
import datetime
import html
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


ENGINES = [("Google", "https://www.google.com/search?q="), ("Bing", "https://www.bing.com/search?q="),
           ("DuckDuckGo", "https://duckduckgo.com/?q=")]
NAME_SITES = ["linkedin.com", "boe.es", "researchgate.net", "scribd.com", "facebook.com"]
MANAGE = [("Breaches of an email address (type it there)", "https://haveibeenpwned.com/"),
          ("Google: results about you. Add your name, phone and email; it alerts on new hits and files removals",
           "https://myactivity.google.com/results-about-you"),
          ("Truecaller: the name others' address books give a number; unlist it (deactivate your account first)",
           "https://www.truecaller.com/unlisting"),
          ("Official gazette search, for name and ID number (type them there)", "https://www.boe.es/buscar/boe.php"),
          ("Spanish Robinson list: opt out of advertising calls", "https://www.listarobinson.es/"),
          ("Spanish data protection agency: erasure rights", "https://www.aepd.es/")]
# Checks no link can make: done in the user's own apps and settings. Shown on the links page.
PHONE_CHECKS = [
    "Caller-ID apps (Truecaller, GetContact, Sync.me): look your own number up in the app, or ask someone "
    "who has it installed. It shows the name and tags other people saved for you.",
    "Payment and messaging apps show your name to anyone who has the number: Bizum when they send you money, "
    "WhatsApp, Telegram and Signal through the profile name, photo and About. Check who can see each.",
    "Social networks: the 'find me by phone number' setting (LinkedIn, Facebook, Instagram, X, TikTok) and "
    "whether the number is on the profile's contact info.",
    "Your own documents: every CV, cover letter or form you sent or published with the number, and the "
    "history of your public repositories (privacy_check.py --history).",
]


def phone_forms(phone: str) -> list[str]:
    """The ways a number tends to be written: national, international and grouped by 3 or by 2."""
    digits = re.sub(r"\D", "", phone)
    national = digits[-9:]
    prefix = digits[:-9]
    by3 = f"{national[:3]} {national[3:6]} {national[6:]}"
    by2 = f"{national[:3]} {national[3:5]} {national[5:7]} {national[7:]}"
    forms = [phone.strip(), national, by3, by2, by3.replace(" ", "."), by3.replace(" ", "-")]
    if prefix:
        forms += [f"+{prefix} {by3}", f"+{prefix}{national}", f"00{prefix}{national}"]
    return list(dict.fromkeys(forms))


def searches(identity: dict) -> list[tuple[str, str]]:
    """(group, query) pairs. Government ID numbers are deliberately not accepted."""
    found = []
    for name in identity.get("names", []):
        found.append(("Name", f'"{name}"'))
        found += [("Name", f'"{name}" site:{site}') for site in NAME_SITES]
        found.append(("Name", f'"{name}" filetype:pdf'))
    found += [("Email", f'"{email}"') for email in identity.get("emails", [])]
    for phone in identity.get("phones", []):
        forms = phone_forms(phone)
        # Engines cut long OR chains, so the spellings go in groups of four.
        found += [("Phone", " OR ".join(f'"{form}"' for form in forms[i:i + 4])) for i in range(0, len(forms), 4)]
        for name in identity.get("names", []):
            found.append(("Phone and name", f'"{name}" ("{forms[0]}" OR "{forms[1]}")'))
        found.append(("Phone", f'"{forms[1]}" filetype:pdf'))
    for name in identity.get("names", []):
        found += [("Name and handle", f'"{name}" "{handle}"') for handle in identity.get("handles", [])]
    return found


def links_page(identity: dict) -> str:
    rows, group = [], None
    for heading, query in searches(identity):
        if heading != group:
            rows.append(f"<h2>{heading}</h2>")
            group = heading
        engines = " · ".join(
            f'<a href="{base}{urllib.parse.quote_plus(query)}" rel="noreferrer" target="_blank">{engine}</a>'
            for engine, base in ENGINES)
        rows.append(f"<p><code>{html.escape(query)}</code><br>{engines}</p>")
    if identity.get("phones"):
        rows.append("<h2>Phone: check in your own apps</h2>")
        rows += [f"<p>{html.escape(check)}</p>" for check in PHONE_CHECKS]
    rows.append("<h2>Check and remove</h2>")
    rows += [f'<p><a href="{url}" rel="noreferrer" target="_blank">{label}</a></p>' for label, url in MANAGE]
    return ('<!doctype html><meta charset="utf-8"><meta name="referrer" content="no-referrer">'
            "<title>Footprint searches</title><h1>Your searches</h1>"
            "<p>Private: this file holds your personal data. Opening a link sends that search to the engine.</p>"
            + "".join(rows))


def main() -> None:
    parser = argparse.ArgumentParser(prog="footprint.py")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("scan")
    p.add_argument("handle")
    p.add_argument("--out")
    p = sub.add_parser("diff")
    p.add_argument("old")
    p.add_argument("new")
    p = sub.add_parser("links")
    p.add_argument("identity")
    p.add_argument("--out", required=True)
    args = parser.parse_args()

    if args.command == "links":
        with open(args.identity, encoding="utf-8") as source, open(args.out, "w", encoding="utf-8") as page:
            identity = json.load(source)
            page.write(links_page(identity))
        print(f"{len(searches(identity))} searches written to {args.out}")
        return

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
