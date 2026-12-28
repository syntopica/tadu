"""`server.json` is what the MCP Registry lists; it refuses a release the three files disagree on."""

import json
import re
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8"))
PROJECT = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]


def test_the_name_is_the_readme_marker() -> None:
    readme = (REPO_ROOT / PROJECT["readme"]).read_text(encoding="utf-8")
    assert re.findall(r"<!-- mcp-name: (\S+) -->", readme) == [MANIFEST["name"]]


def test_the_package_is_this_version_of_the_project() -> None:
    [package] = MANIFEST["packages"]
    assert (package["registryType"], package["identifier"]) == ("pypi", PROJECT["name"])
    assert (MANIFEST["version"], package["version"]) == (PROJECT["version"], PROJECT["version"])


def test_the_registry_takes_the_description() -> None:
    assert 1 <= len(MANIFEST["description"]) <= 100
