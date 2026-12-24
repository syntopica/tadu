from argparse import Namespace
from pathlib import Path

import pytest

from tadu.adopt_params import ADOPT_PARAMS
from tadu.adopt_refusal import adopt_refusal
from tadu.local_config import LocalConfig
from tadu.provider import Provider
from tadu.provider_error import ProviderError
from tadu.repository_entry import RepositoryEntry
from tadu.workspace import Workspace

SHOPS = (RepositoryEntry("shop", None), RepositoryEntry("docs", None, access="read"))
WORKSPACE = Workspace(Path("/w"), (*SHOPS, RepositoryEntry("far", None)), (), (), ())
LOCAL = LocalConfig({"shop": Path("/shop"), "docs": Path("/docs")}, None, None)
PROVIDERS = {"mail": Provider("mail", ("/bin/mail",), ())}


def refusal(**given: object) -> str | None:
    args = Namespace(source="mail:a", repository="shop", task=None, no_id=False)
    for param in ADOPT_PARAMS:
        setattr(args, param.name, None)
    for key, value in given.items():
        setattr(args, key, value)
    return adopt_refusal(args, WORKSPACE, LOCAL, PROVIDERS)


@pytest.mark.parametrize(
    ("given", "said"),
    [
        ({"source": "chat:a"}, "no provider chat"),
        ({"repository": "nope"}, "not a repository"),
        ({"repository": "docs"}, "allows read only"),
        ({"repository": "far"}, "no checkout"),
        ({"task": "t-1", "category": "sales"}, "it takes no --category"),
        ({"not_before": "2025-01-01", "defer_until": "2025-01-02"}, "the same key and differ"),
    ],
)
def test_refusals(given: dict[str, object], said: str) -> None:
    assert said in str(refusal(**given))


def test_nothing_to_refuse() -> None:
    assert refusal() is None
    assert refusal(task="t-1") is None


def test_a_source_without_a_provider_name() -> None:
    with pytest.raises(ProviderError):
        refusal(source="a")
