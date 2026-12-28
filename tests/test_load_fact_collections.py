import json
from pathlib import Path

import pytest
from git_repo import git_repo
from with_slashes import with_slashes
from write_files import write_files

from tadu.find_fact_manifests import find_fact_manifests
from tadu.load_fact_collections import load_fact_collections

GOOD = json.dumps({"tadu": 2, "record": "fact", "topics": {}, "predicates": {}})


def test_a_bad_manifest_is_skipped_with_one_warning_returned(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path)
    write_files(
        root,
        {
            "a/tadu-facts.json": GOOD,
            "b/tadu-facts.json": '{"tadu": 2, "bad": 1}',
            "c/tadu-facts.json": '{"tadu": 3}',
            "d/tadu-facts.json": GOOD,
        },
    )
    found, err = load_fact_collections(find_fact_manifests(root))
    assert [c.directory.name for c in found] == ["a", "d"]
    assert capsys.readouterr().err == ""
    assert len(err) == 2
    assert "b/tadu-facts.json" in with_slashes(err[0])
    assert "upgrade tadu" in err[1]
