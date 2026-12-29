import json
from pathlib import Path

import pytest
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_tree import B, C, D


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return record_repo(tmp_path_factory.mktemp("set"))


def stored(repo: Path, subject: str) -> dict[str, object]:
    loaded: dict[str, object] = json.loads(records(repo, "findings")[subject].read_text())
    return loaded


def test_ids_added_are_stamped_and_ids_removed_lose_their_stamp(repo: Path) -> None:
    finding = add_finding(repo, "one", "--fact", B)
    check = add_check(repo, "objection")
    old = stored(repo, "one")["seen"]
    words = (f"facts+={C[:10]}", f"checks={check[:10]}", "missing+=The inventory", "favours=tenant")
    assert run(repo, "finding", "set", finding, *words, "--write") == 0
    now = stored(repo, "one")
    assert (now["facts"], now["checks"], now["favours"]) == ([B, C], [check], "tenant")
    seen = now["seen"]
    assert isinstance(seen, dict)
    assert isinstance(old, dict)
    assert (set(seen), seen[B]) == ({B, C, check}, old[B])
    words = (f"facts-={B[:37]}", "missing-=The inv", "favours=", 'notes=["a", "b"]')
    assert run(repo, "finding", "set", finding, *words, "--write") == 0
    now = stored(repo, "one")
    assert (now["facts"], now["notes"]) == ([C], ["a", "b"])
    assert not {"missing", "favours"} & set(now)


@pytest.mark.parametrize(
    ("word", "refusal"),
    [
        ("reviewed=2026-01-01", (1, "reviewed: cannot be set")),
        ("seen={}", (1, "seen: cannot be set")),
        ("strength+=firm", (1, "strength: holds one value")),
        ("strength=sure", (1, "strength: must be one of firm")),
        ("facts-=f-zzz", (1, "'f-zzz' names 0 of its items")),
        ("facts=", (1, "at least one fact or check")),
        ("topic=zed", (1, "topic: not declared")),
        ("facts+=f-00000000", (2, "f-00000000")),
        ("checks+=c-00000000", (2, "no check c-00000000")),
        ("corrects=n-00000000", (2, "no finding n-00000000")),
        ("x-clause+=8", (1, "x-clause: holds one value")),
        ("clause=8", (1, "clause: cannot be set")),
        ("nonsense", (2, "is not key=value")),
    ],
)
def test_a_refused_change(
    repo: Path, capsys: pytest.CaptureFixture[str], word: str, refusal: tuple[int, str]
) -> None:
    if "two" not in records(repo, "findings"):
        add_finding(repo, "two", "--fact", D)
    path = records(repo, "findings")["two"]
    before = path.read_text()
    assert run(repo, "finding", "set", path.stem, word, "--write") == refusal[0]
    assert refusal[1] in capsys.readouterr().err
    assert path.read_text() == before


def test_an_extension_key_is_set_and_removed(repo: Path) -> None:
    finding = add_finding(repo, "four", "--fact", B)
    words = ("x-clause=Page 3, a = b", "x-law=")
    assert run(repo, "finding", "set", finding, *words, "--write") == 0
    now = stored(repo, "four")
    assert (now["x-clause"], "x-law" in now) == ("Page 3, a = b", False)
    assert run(repo, "finding", "set", finding, "x-clause=", "--write") == 0
    assert "x-clause" not in stored(repo, "four")


def test_a_dry_run_writes_nothing(repo: Path) -> None:
    finding = add_finding(repo, "three", "--fact", B)
    before = stored(repo, "three")
    assert run(repo, "finding", "set", finding, "strength=risk") == 0
    assert stored(repo, "three") == before


def test_a_finding_on_a_lost_fact_cannot_be_saved(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = record_repo(tmp_path)
    finding = add_finding(repo, "one", "--fact", B, "--fact", C)
    next((repo / "facts").glob(f"*/{B}.json")).unlink()
    assert run(repo, "finding", "show", finding) == 0
    assert f"rests on: {B}: unknown or unreadable" in capsys.readouterr().out
    assert run(repo, "finding", "set", finding, "strength=risk") == 1
    assert "no such fact or check" in capsys.readouterr().err
