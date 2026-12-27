import json
from pathlib import Path

import pytest
from task_backlog import task_backlog

from tadu.category_slug import category_slug
from tadu.cli import main

CONFIG = {"tadu": 2, "categories": {"general": "General", "web": "Launch Week", "ops": "Support"}}


@pytest.mark.parametrize(
    ("given", "slug"),
    [
        ("web", "web"),
        ("other", "other"),
        (" launch week", "web"),
        ("Front end / CSS", "front-end-css"),
        ("***", "***"),
        ("support", "ops"),
        ("general", "general"),
    ],
)
def test_a_category_is_found_by_its_name(tmp_path: Path, given: str, slug: str) -> None:
    root = task_backlog(tmp_path, [], CONFIG)
    assert category_slug(root / ".tadu", given) == slug


def test_an_unreadable_config_leaves_the_names_slug(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [], CONFIG)
    (root / ".tadu" / "tadu.json").write_text("{")
    assert category_slug(root / ".tadu", "Launch Week") == "launch-week"


def test_add_and_set_write_the_slug_and_say_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [], CONFIG)
    assert main(["add", str(root), "--title", "a", "--category", "Launch Week", "--write"]) == 0
    assert "tadu: category 'Launch Week' is written as its slug, web" in capsys.readouterr().err
    path = next((root / ".tadu" / "open").glob("*.json"))
    assert json.loads(path.read_text())["category"] == "web"
    assert main(["set", "--root", str(root), path.stem, "category=General", "--write"]) == 0
    assert "its slug, general" in capsys.readouterr().err
    assert json.loads(path.read_text())["category"] == "general"
