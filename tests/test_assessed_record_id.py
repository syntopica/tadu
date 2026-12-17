"""`assessment show` takes the id that `assessment settle` takes."""

from pathlib import Path

import pytest
from assessment_repo import object_to, opine, said
from record_repo import record_repo
from sample_fact_tree import B, C


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def test_an_assessment_id_or_prefix_shows_the_record_it_judges(repo: Path) -> None:
    one = object_to(repo, B)
    opine(repo, C)
    shown = said(repo, "assessment", "show", B)
    assert one in shown[1]
    assert said(repo, "assessment", "show", one) == shown
    assert said(repo, "assessment", "show", one[:10]) == shown


def test_an_unknown_assessment_is_named_as_one(repo: Path) -> None:
    status, _, err = said(repo, "assessment", "show", "a-00000000")
    assert status == 2
    assert "no assessment a-00000000" in err
