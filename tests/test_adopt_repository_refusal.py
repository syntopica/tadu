from pathlib import Path

import pytest

from tadu.adopt_repository_refusal import adopt_repository_refusal
from tadu.local_config import LocalConfig
from tadu.repository_entry import RepositoryEntry
from tadu.workspace import Workspace

ENTRIES = (RepositoryEntry("shop", None), RepositoryEntry("docs", None, access="read"))
WORKSPACE = Workspace(Path("/w"), (*ENTRIES, RepositoryEntry("far", None)), (), (), ())
LOCAL = LocalConfig({"shop": Path("/shop"), "docs": Path("/docs")}, None, None)


@pytest.mark.parametrize(
    ("key", "said"),
    [("nope", "not a repository"), ("docs", "allows read only"), ("far", "no checkout")],
)
def test_refusals(key: str, said: str) -> None:
    assert said in str(adopt_repository_refusal(key, WORKSPACE, LOCAL))


def test_nothing_to_refuse() -> None:
    assert adopt_repository_refusal("shop", WORKSPACE, LOCAL) is None
