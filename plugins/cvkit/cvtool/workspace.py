"""Locate the workspace that holds `_private/` (profile) and `_generated/` (applications).

Precedence:

1. the CV_WORKSPACE environment variable;
2. the current directory, when it contains `_private/` (the usual case for the installed
   plugin: Claude Code is open in the private folder);
3. in a clone of the cvkit repository: the `workspace` key of `cvkit.config.json` at the
   clone root, then the clone root itself;
4. outside a clone (plugin installed from the marketplace): the current directory.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

CONFIG_FILENAME = "cvkit.config.json"
ENV_VAR = "CV_WORKSPACE"
MARKETPLACE_MANIFEST = Path(".claude-plugin") / "marketplace.json"


@dataclass(frozen=True)
class Workspace:
    root: Path
    source: str  # "env" | "cwd" | "config" | "default"

    @property
    def private_dir(self) -> Path:
        return self.root / "_private"

    @property
    def generated_dir(self) -> Path:
        return self.root / "_generated"


def resolve_workspace(
    clone_root: Path | None,
    env: Mapping[str, str] | None = None,
    cwd: Path | None = None,
) -> Workspace:
    """`clone_root` is the cvkit clone the toolchain runs from, or None for an installed plugin."""
    env = os.environ if env is None else env
    cwd = Path.cwd() if cwd is None else Path(cwd)

    from_env = env.get(ENV_VAR)
    if from_env:
        return Workspace(Path(from_env).expanduser(), "env")

    if (cwd / "_private").is_dir():
        return Workspace(cwd, "cwd")

    if clone_root is None:
        return Workspace(cwd, "default")

    clone_root = Path(clone_root)
    config_path = clone_root / CONFIG_FILENAME
    if config_path.is_file():
        data = json.loads(config_path.read_text(encoding="utf-8"))
        target = data.get("workspace")
        if target:
            return Workspace(Path(target).expanduser(), "config")

    return Workspace(clone_root, "default")


def plugin_root() -> Path:
    """The plugin folder: `cvtool/`, the CLI scripts, `templates/` and `skills/` live in it."""
    return Path(__file__).resolve().parent.parent


def find_clone_root(plugin_dir: Path) -> Path | None:
    """The cvkit clone that holds `plugin_dir` at `plugins/<name>/`, or None.

    An installed plugin is a copy of the plugin folder alone, so nothing above it is the repo.
    """
    candidate = Path(plugin_dir).parent.parent
    if Path(plugin_dir).parent.name == "plugins" and (candidate / MARKETPLACE_MANIFEST).is_file():
        return candidate
    return None


def clone_root() -> Path | None:
    return find_clone_root(plugin_root())
