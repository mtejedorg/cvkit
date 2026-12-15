import json
from pathlib import Path

from cvtool.workspace import clone_root, find_clone_root, plugin_root, resolve_workspace


def _empty(tmp_path: Path) -> Path:
    """A current directory with no `_private/`, so the clone fallbacks are what gets tested."""
    cwd = tmp_path / "somewhere"
    cwd.mkdir()
    return cwd


def _private_cwd(tmp_path: Path) -> Path:
    cwd = tmp_path / "my-career-data"
    (cwd / "_private").mkdir(parents=True)
    return cwd


def test_default_falls_back_to_clone_root(tmp_path: Path):
    ws = resolve_workspace(tmp_path, env={}, cwd=_empty(tmp_path))
    assert ws.root == tmp_path
    assert ws.private_dir == tmp_path / "_private"
    assert ws.generated_dir == tmp_path / "_generated"
    assert ws.source == "default"


def test_config_file_wins_over_default(tmp_path: Path):
    target = tmp_path / "elsewhere"
    (tmp_path / "cvkit.config.json").write_text(
        json.dumps({"workspace": str(target)}), encoding="utf-8"
    )
    ws = resolve_workspace(tmp_path, env={}, cwd=_empty(tmp_path))
    assert ws.root == target
    assert ws.source == "config"


def test_env_wins_over_config(tmp_path: Path):
    (tmp_path / "cvkit.config.json").write_text(
        json.dumps({"workspace": str(tmp_path / "from_config")}), encoding="utf-8"
    )
    env_target = tmp_path / "from_env"
    ws = resolve_workspace(tmp_path, env={"CV_WORKSPACE": str(env_target)}, cwd=_empty(tmp_path))
    assert ws.root == env_target
    assert ws.source == "env"


def test_cwd_with_private_folder_is_the_workspace_for_an_installed_plugin(tmp_path: Path):
    cwd = _private_cwd(tmp_path)
    ws = resolve_workspace(None, env={}, cwd=cwd)
    assert ws.root == cwd
    assert ws.source == "cwd"


def test_cwd_with_private_folder_wins_over_clone_config(tmp_path: Path):
    clone = tmp_path / "clone"
    clone.mkdir()
    (clone / "cvkit.config.json").write_text(
        json.dumps({"workspace": str(tmp_path / "from_config")}), encoding="utf-8"
    )
    cwd = _private_cwd(tmp_path)
    ws = resolve_workspace(clone, env={}, cwd=cwd)
    assert ws.root == cwd
    assert ws.source == "cwd"


def test_env_wins_over_cwd_with_private_folder(tmp_path: Path):
    env_target = tmp_path / "from_env"
    ws = resolve_workspace(None, env={"CV_WORKSPACE": str(env_target)}, cwd=_private_cwd(tmp_path))
    assert ws.root == env_target
    assert ws.source == "env"


def test_private_must_be_a_folder(tmp_path: Path):
    cwd = _empty(tmp_path)
    (cwd / "_private").write_text("not a folder", encoding="utf-8")
    ws = resolve_workspace(tmp_path, env={}, cwd=cwd)
    assert ws.root == tmp_path
    assert ws.source == "default"


def test_installed_plugin_without_private_folder_uses_cwd(tmp_path: Path):
    cwd = _empty(tmp_path)
    ws = resolve_workspace(None, env={}, cwd=cwd)
    assert ws.root == cwd
    assert ws.source == "default"


def test_cwd_defaults_to_the_process_directory(tmp_path: Path, monkeypatch):
    cwd = _private_cwd(tmp_path)
    monkeypatch.chdir(cwd)
    ws = resolve_workspace(None, env={})
    assert ws.root == cwd
    assert ws.source == "cwd"


def test_clone_root_found_from_the_plugin_folder(tmp_path: Path):
    plugin = tmp_path / "plugins" / "cvkit"
    plugin.mkdir(parents=True)
    assert find_clone_root(plugin) is None
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text("{}", encoding="utf-8")
    assert find_clone_root(plugin) == tmp_path


def test_installed_copy_has_no_clone_root(tmp_path: Path):
    # Shape of the plugin cache: <cache>/<marketplace>/<plugin>/<version>/
    installed = tmp_path / "cache" / "mtejedorg-cvkit" / "cvkit" / "0123456789ab"
    installed.mkdir(parents=True)
    assert find_clone_root(installed) is None


def test_this_checkout_is_a_clone():
    root = clone_root()
    assert root is not None
    assert plugin_root() == root / "plugins" / "cvkit"
