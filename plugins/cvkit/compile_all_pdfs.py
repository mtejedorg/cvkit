#!/usr/bin/env python3
"""Compile the Markdown files of one application folder (or all) to A4 PDFs.

Usage:
    python compile_all_pdfs.py "<FolderName>" [--force] [--public] [--lang es]
    python compile_all_pdfs.py                  # every folder, only stale PDFs

Folders live in <workspace>/_generated/. The workspace is resolved from
CV_WORKSPACE, the current directory when it holds _private/, or a clone's
cvkit.config.json and root (see cvtool/workspace.py).
--public writes the same <name>.pdf with every <span class="private"> removed (the phone):
one PDF per Markdown either way. Use it for the CVs a website offers.
--lang sets the document language (HTML lang and the PDF's language tag), default en.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cvtool.compile import compile_folder, find_edge
from cvtool.workspace import clone_root, resolve_workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", help='application folder name, e.g. "Acme_Corp" (or _generated/Acme_Corp)')
    parser.add_argument("--force", action="store_true", help="recompile even if the PDF is newer than the Markdown")
    parser.add_argument("--public", action="store_true", help="build the PDFs without private spans (phone), for a website")
    parser.add_argument("--lang", default="en", help="document language as a BCP 47 tag, e.g. en, es, de (default en)")
    args = parser.parse_args(argv)

    ws = resolve_workspace(clone_root())
    generated = ws.generated_dir
    if not generated.is_dir():
        print(f"Output folder not found: {generated}. Create _generated/<FolderName>/ with your Markdown files first.", file=sys.stderr)
        return 1

    edge = find_edge()
    if args.folder:
        name = Path(args.folder.rstrip("/\\")).name
        folders = [generated / name]
        if not folders[0].is_dir():
            print(f"No such folder: {folders[0]}", file=sys.stderr)
            return 1
        force = True if not args.force else args.force
    else:
        folders = [p for p in sorted(generated.iterdir()) if p.is_dir()]
        force = args.force

    total = 0
    for folder in folders:
        try:
            total += len(compile_folder(folder, force=force, public=args.public, lang=args.lang, edge_path=edge))
        except Exception as exc:  # keep going with the other folders
            print(f"Error compiling {folder}: {exc}", file=sys.stderr)
    print(f"{total} PDF(s) written (workspace: {ws.root}, via {ws.source}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
