import json
from pathlib import Path

import pytest
from record_repo import add_finding, record_repo, run
from sample_fact_tree import A, B

from tadu.cli import main


@pytest.fixture(scope="module")
def ids(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, str]]:
    repo = record_repo(tmp_path_factory.mktemp("findings"))
    out = {"old": add_finding(repo, "old", "--fact", B)}
    out["held"] = add_finding(
        repo, "held", "--fact", B, "--corrects", out["old"], "--person", "tenant"
    )
    out["moved"] = add_finding(repo, "moved", "--fact", A, "--favours", "tenant")
    return repo, out


@pytest.mark.parametrize(
    ("more", "expected"),
    [
        ((), ["held", "moved"]),
        (("--review",), ["moved"]),
        (("--all",), ["held", "moved", "old"]),
        (("--person", "tenant"), ["held"]),
        (("--subject", "moved"), ["moved"]),
        (("--topic", "tax"), []),
    ],
)
def test_the_filters(
    ids: tuple[Path, dict[str, str]],
    capsys: pytest.CaptureFixture[str],
    more: tuple[str, ...],
    expected: list[str],
) -> None:
    repo, by = ids
    capsys.readouterr()
    assert run(repo, "finding", "list", *more) == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == [by[name] for name in expected]


def test_the_line_and_the_json(
    ids: tuple[Path, dict[str, str]], capsys: pytest.CaptureFixture[str]
) -> None:
    repo, by = ids
    capsys.readouterr()
    assert main(["finding", "list", "--review", "--dir", str(repo)]) == 0
    line = capsys.readouterr().out
    assert line.startswith(f"{by['moved']} review housing/moved firm favours=tenant reviewed=")
    assert line.endswith(": The deposit is due.\n")
    assert run(repo, "finding", "list", "--all", "--json") == 0
    assert [f["status"] for f in json.loads(capsys.readouterr().out)] == [
        "held",
        "review",
        "corrected",
    ]


def test_show_prints_the_ground_and_the_corrections(
    ids: tuple[Path, dict[str, str]], capsys: pytest.CaptureFixture[str]
) -> None:
    repo, by = ids
    capsys.readouterr()
    assert run(repo, "finding", "show", by["old"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert " corrected housing/old " in lines[0]
    assert f'rests on: {B} a/letter-received verified value="2026-03-20": unchanged' in lines
    assert lines[-1] == f"corrected by: {by['held']}"
    assert run(repo, "finding", "show", "n-00000000") == 2
    assert "tadu finding show: no finding n-00000000" in capsys.readouterr().err
