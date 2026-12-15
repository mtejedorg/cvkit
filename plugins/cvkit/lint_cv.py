#!/usr/bin/env python3
"""Check the Markdown of one application folder against the length budget and wording rules.

Usage:
    python lint_cv.py "<FolderName>"        # CV, cover letter and project portfolio in the folder
    python lint_cv.py path/to/CV_Name.md    # one file

Budget: summary 50-70 words, main role at most 7 bullets, bullets at most 35 words,
skills at most 7 rows, cover letter at most 380 words (subject and sign-off included),
at most 2 percentages per CV. Also banned phrases, stock connectors, em-dashes, meta text
and lists without a blank line before them. Exit code 1 when anything is found.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cvtool.lint import lint_file, lint_folder
from cvtool.workspace import clone_root, resolve_workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", help='application folder name (in <workspace>/_generated/) or a path to a .md file or folder')
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    target = Path(args.target)
    if target.is_file():
        issues = lint_file(target)
        if issues is None:
            print(f"Not a CV, cover letter or project portfolio: {target.name}", file=sys.stderr)
            return 1
        results = {target.name: issues}
    else:
        folder = target if target.is_dir() else resolve_workspace(clone_root()).generated_dir / target.name
        if not folder.is_dir():
            print(f"No such folder: {folder}", file=sys.stderr)
            return 1
        results = lint_folder(folder)
        if not results:
            print(f"No CV, cover letter or project portfolio in {folder}", file=sys.stderr)
            return 1

    failed = 0
    for name, issues in results.items():
        if issues:
            failed += len(issues)
            print(f"FAILED: {name}")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"Clean: {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
