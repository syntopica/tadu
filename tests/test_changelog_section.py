"""release/changelog_section.sh gives a release its notes, and stops one that has none."""

import subprocess
import tomllib
from pathlib import Path

from bash_path import BASH

ROOT = Path(__file__).parents[1]


def section(version: str, root: Path = ROOT) -> subprocess.CompletedProcess[str]:
    script = ROOT / "release" / "changelog_section.sh"
    return subprocess.run(  # noqa: S603
        [BASH, str(script), version], cwd=root, capture_output=True, text=True, check=False
    )


def test_the_section_of_a_version_ends_at_the_next_heading(tmp_path: Path) -> None:
    text = "# Changelog\n\n## 1.1.0 (2026-02-01)\n\n### Added\n\n- One.\n\n## 1.0.0\n\n- Two.\n\n## 0.9.0\n"
    (tmp_path / "CHANGELOG.md").write_text(text, encoding="utf-8")
    assert section("1.1.0", tmp_path).stdout == "### Added\n\n- One.\n\n"
    assert section("1.0.0", tmp_path).stdout == "- Two.\n\n"


def test_a_wrapped_paragraph_becomes_one_line(tmp_path: Path) -> None:
    text = """## 1.0.0

A first
line.

### Added
- One ends in
  409. The rest
  --of it.
  - Inner
    item.

```sh
tadu init
  tadu next
```
"""
    (tmp_path / "CHANGELOG.md").write_text(text, encoding="utf-8")
    joined = text.removeprefix("## 1.0.0\n\n").replace("first\nline", "first line")
    joined = joined.replace("in\n  409. The rest\n  --of", "in 409. The rest --of")
    joined = joined.replace("Inner\n    item", "Inner item")
    assert section("1.0.0", tmp_path).stdout == joined


def test_a_version_without_notes_fails(tmp_path: Path) -> None:
    (tmp_path / "CHANGELOG.md").write_text("## 1.1.0\n\n- One.\n\n## 0.9.0\n\n", encoding="utf-8")
    for version in ("0.9.0", "1.1", "2.0.0"):
        result = section(version, tmp_path)
        assert (result.returncode, result.stdout) == (1, "")
        assert result.stderr == f"CHANGELOG.md has no section for {version}\n"


def test_the_current_version_has_notes() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert section(project["version"]).returncode == 0
