import json
from pathlib import Path

import pytest
from fact_history_repo import fact_file
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B

from tadu.cli import main


def test_doctor_reports_each_fact_of_a_collection_deleted_in_history(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path)
    files = {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A), **fact_file(B)}
    commit(root, files, "verify")
    gone = commit(root, dict.fromkeys(files, ""), "delete the collection")
    assert main(["doctor", str(root)]) == 1
    lines = [line for line in capsys.readouterr().out.splitlines() if "V007" in line]
    assert len(lines) == 2
    assert all(gone in line and "error" in line for line in lines)
    assert {line.split()[5] for line in lines} == {A, B}
