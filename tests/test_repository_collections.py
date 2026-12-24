import json
from pathlib import Path

from git_repo import git_repo
from write_files import write_files

from tadu.repository_collections import repository_collections

GOOD = json.dumps({"tadu": 2, "record": "fact", "topics": {}, "predicates": {}})


def test_the_collections_of_a_checkout_come_by_path(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    write_files(root, {f"{name}/tadu-facts.json": GOOD for name in ("b", "a")})
    found, warnings = repository_collections(root)
    assert [c.directory.name for c in found] == ["a", "b"]
    assert warnings == ()
