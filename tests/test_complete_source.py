import json
from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.complete_source import complete_source
from tadu.provider import Provider
from tadu.provider_error import ProviderError
from tadu.provider_items import provider_items


def answering(directory: Path, answer: dict[str, object]) -> Provider:
    text = json.dumps({"protocol": 1, **answer})
    return Provider("mail", tuple(fake_provider(directory, {}, answer=text)), ())


def test_complete(tmp_path: Path) -> None:
    items = {"a": {"state": "open", "revision": "r1"}}
    provider = Provider("mail", tuple(fake_provider(tmp_path, items)), ())
    assert complete_source(provider, "a", "r0") == ("changed", None)
    assert complete_source(provider, "a", "r1") == ("completed", None)
    assert provider_items(provider, ("a",))["a"].state == "completed"


def test_a_refusal_says_why(tmp_path: Path) -> None:
    provider = answering(tmp_path, {"result": "refused", "reason": "not\x1b\nhere"})
    assert complete_source(provider, "a", "r") == ("refused", "not here")


@pytest.mark.parametrize(
    "answer",
    [
        {"result": "refused"},
        {"result": "refused", "reason": 3},
        {"result": "refused", "reason": " \x1b "},
        {"result": "done"},
        {"result": []},
        {},
    ],
)
def test_a_refusal_needs_a_reason(tmp_path: Path, answer: dict[str, object]) -> None:
    with pytest.raises(ProviderError):
        complete_source(answering(tmp_path, answer), "a", "r")
