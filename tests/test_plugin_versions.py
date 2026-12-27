"""The plugins carry the version of the package, so a release cannot leave one behind."""

import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_plugin_manifest_has_the_package_version() -> None:
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    claude = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
    found = [market["plugins"][0]["version"], claude["version"], codex["version"]]
    assert found == [version] * 3
