import json
from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.program_error import ProgramError
from tadu.provider import Provider
from tadu.provider_item import ProviderItem
from tadu.provider_items_each import provider_items_each

GOOD = {"state": "open", "revision": "r"}


def asked(directory: Path) -> list[list[str]]:
    lines = (directory / "requests.jsonl").read_text().splitlines()
    return [json.loads(line)["ids"] for line in lines]


def test_one_request_when_all_is_well(tmp_path: Path) -> None:
    fake = Provider("mail", tuple(fake_provider(tmp_path, {"a": GOOD, "b": GOOD})), ())
    found = provider_items_each(fake, ("a", "b"))
    assert found == {key: ProviderItem(key, "open", "r", None, ()) for key in "ab"}
    assert asked(tmp_path) == [["a", "b"]]
    assert provider_items_each(fake, ()) == {}
    assert len(asked(tmp_path)) == 1


def test_one_bad_item_fails_alone(tmp_path: Path) -> None:
    items = {"a": GOOD, "b": {"state": "open"}, "c": GOOD}
    fake = Provider("mail", tuple(fake_provider(tmp_path, items)), ())
    found = provider_items_each(fake, ("a", "b", "c"))
    assert isinstance(found["a"], ProviderItem)
    assert isinstance(found["b"], str)
    assert "revision" in found["b"]
    assert isinstance(found["c"], ProviderItem)
    assert asked(tmp_path) == [["a", "b", "c"], ["a"], ["b"], ["c"]]


def test_a_failed_exit_is_asked_again_one_by_one(tmp_path: Path) -> None:
    fake = Provider("mail", tuple(fake_provider(tmp_path, {}, exit_code=1)), ())
    found = provider_items_each(fake, ("a", "b"))
    assert set(found) == {"a", "b"}
    assert all("exit status 1" in str(text) for text in found.values())
    assert asked(tmp_path) == [["a", "b"], ["a"], ["b"]]


def test_a_single_id_is_not_asked_twice(tmp_path: Path) -> None:
    fake = Provider("mail", tuple(fake_provider(tmp_path, {}, exit_code=1)), ())
    assert set(provider_items_each(fake, ("a", "a"))) == {"a"}
    assert asked(tmp_path) == [["a"]]


def test_a_timeout_is_not_repeated_for_each_id(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[object] = []

    def late(*args: object, **_: object) -> None:
        calls.append(args)
        msg = "no answer"
        raise ProgramError(msg)

    monkeypatch.setattr("tadu.provider_answer.run_program", late)
    found = provider_items_each(Provider("mail", ("/bin/x",), ()), ("a", "b"))
    assert found == dict.fromkeys("ab", "provider mail: no answer")
    assert len(calls) == 1


def test_a_timeout_while_asking_one_by_one_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    failures = [ProgramError("big", flooded=True), ProgramError("big", flooded=True)]
    failures.append(ProgramError("no answer"))
    calls: list[object] = []

    def fail(*args: object, **_: object) -> None:
        calls.append(args)
        raise failures[len(calls) - 1]

    monkeypatch.setattr("tadu.provider_answer.run_program", fail)
    found = provider_items_each(Provider("mail", ("/bin/x",), ()), ("a", "b", "c"))
    assert found == {
        "a": "provider mail: big",
        "b": "provider mail: no answer",
        "c": "provider mail: no answer",
    }
    assert len(calls) == 3


def test_a_hundred_ids_go_in_one_request(tmp_path: Path) -> None:
    ids = tuple(f"i{number:03}" for number in range(101))
    fake = Provider("mail", tuple(fake_provider(tmp_path, dict.fromkeys(ids, GOOD))), ())
    found = provider_items_each(fake, ids)
    assert list(found) == list(ids)
    assert all(isinstance(item, ProviderItem) for item in found.values())
    assert asked(tmp_path) == [list(ids[:100]), [ids[100]]]


def test_a_bad_item_leaves_the_other_batch_alone(tmp_path: Path) -> None:
    ids = tuple(f"i{number:03}" for number in range(102))
    items = dict.fromkeys(ids, GOOD) | {ids[101]: {"state": "open"}}
    fake = Provider("mail", tuple(fake_provider(tmp_path, items)), ())
    found = provider_items_each(fake, ids)
    assert [key for key, item in found.items() if isinstance(item, str)] == [ids[101]]
    assert asked(tmp_path) == [list(ids[:100]), list(ids[100:]), [ids[100]], [ids[101]]]


def test_a_silent_provider_is_not_asked_the_next_batch(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[object] = []

    def late(*args: object, **_: object) -> None:
        calls.append(args)
        msg = "no answer"
        raise ProgramError(msg)

    monkeypatch.setattr("tadu.provider_answer.run_program", late)
    ids = tuple(f"i{number:03}" for number in range(250))
    found = provider_items_each(Provider("mail", ("/bin/x",), ()), ids)
    assert found == dict.fromkeys(ids, "provider mail: no answer")
    assert len(calls) == 1
