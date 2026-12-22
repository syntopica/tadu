import json
from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.provider import Provider
from tadu.provider_error import ProviderError
from tadu.provider_items import provider_items

OPEN = '{"id": "a", "state": "open", "revision": "r"'


def provider(directory: Path, items: dict[str, object], answer: str | None = None) -> Provider:
    return Provider("mail", tuple(fake_provider(directory, items, answer=answer)), ())


def test_items_by_id_and_the_request(tmp_path: Path) -> None:
    fake = provider(tmp_path, {"a": {"state": "open", "revision": "r1"}})
    found = provider_items(fake, ("a", "b", "a"), details=True)
    assert {key: item.state for key, item in found.items()} == {"a": "open", "b": "missing"}
    assert json.loads((tmp_path / "requests.jsonl").read_text()) == {
        "protocol": 1,
        "operation": "get",
        "ids": ["a", "b"],
        "details": True,
    }


def test_no_ids_ask_nothing(tmp_path: Path) -> None:
    assert provider_items(provider(tmp_path, {}), ()) == {}
    assert not (tmp_path / "requests.jsonl").exists()


@pytest.mark.parametrize(
    "answer",
    [
        "",
        "[]",
        '{"protocol": 2, "items": []}',
        '{"protocol": 1, "items": []}',
        '{"protocol": 1, "items": {}}',
        '{"protocol": 1, "items": [{"id": "b", "state": "open", "revision": "r"}]}',
        '{"protocol": 1, "items": [{"id": "a", "state": "closed", "revision": "r"}]}',
        '{"protocol": 1, "items": [{"id": "a", "state": "open"}]}',
        '{"protocol": true, "items": []}',
        f'{{"protocol": 1, "items": [{OPEN}, "title": 3}}]}}',
        f'{{"protocol": 1, "items": [{OPEN}, "parts": ["x", null]}}]}}',
        f'{{"protocol": 1, "items": [{OPEN}}}, {OPEN}}}]}}',
    ],
)
def test_an_answer_that_does_not_fit(tmp_path: Path, answer: str) -> None:
    with pytest.raises(ProviderError):
        provider_items(provider(tmp_path, {}, answer), ("a",))
