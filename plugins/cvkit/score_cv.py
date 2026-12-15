#!/usr/bin/env python3
"""Score one application from its saved posting (JD.md), its CV and the lint result.

Usage:
    python score_cv.py "<FolderName>"

Reads the ranked must-have lines of <workspace>/_generated/<Folder>/JD.md (format in
cvtool/score.py and templates/JD_template.md) and prints evidence coverage (50),
placement (20), content quality (15) and keyword match (15). A part JD.md has no data
for is printed as "not computed" and left out of the total.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cvtool.score import score_folder
from cvtool.workspace import clone_root, resolve_workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="application folder name (in <workspace>/_generated/) or a path to it")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    target = Path(args.folder)
    folder = target if target.is_dir() else resolve_workspace(clone_root()).generated_dir / target.name
    try:
        score = score_folder(folder)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if not score.parts:
        for note in score.notes:
            print(note, file=sys.stderr)
        return 1

    print(f"Score: {score.total} of {score.out_of} ({folder.name})")
    for part in score.parts:
        value = "not computed" if part.points is None else f"{part.points:.0f}"
        print(f"  {part.name}: {value} / {part.maximum}  ({part.detail})")
    if score.uncovered:
        print("Uncovered must-haves:")
        for item in score.uncovered:
            print(f"  - {item}")
    for note in score.notes:
        print(f"Note: {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
