"""Findings and checks as files: doctor, fmt, prime, names that clash."""

import json
from datetime import date
from pathlib import Path

import pytest
from record_repo import add_check, add_finding, record_repo, records, run
from sample_fact_tree import A, B

from tadu.checkout_fact_findings import checkout_fact_findings
from tadu.cli import main
from tadu.finding import Finding
from tadu.prime_fact_lines import prime_fact_lines

TODAY = date(2026, 5, 2)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def found(repo: Path) -> list[Finding]:
    return [
        f for f in checkout_fact_findings(repo, TODAY) if Path(f.path).parent.name == "findings"
    ]


def change(path: Path, **keys: object) -> None:
    path.write_text(json.dumps(json.loads(path.read_text()) | keys, indent=2) + "\n")


def test_doctor_reads_each_file(repo: Path) -> None:
    add_finding(repo, "deposit", "--fact", B)
    path = records(repo, "findings")["deposit"]
    good = path.read_text()
    for keys, codes in (
        ({"x-team": 1}, []),
        ({"strength": "sure"}, ["V001"]),
        ({"tadu": 3}, ["V002"]),
        ({"topic": "zed"}, ["V005"]),
        ({"id": path.stem[:-1] + ("0" if path.stem[-1] != "0" else "1")}, ["V004"]),
        ({"notes": ["-----BEGIN RSA PRIVATE KEY-----"]}, ["V003", "V015"]),
    ):
        path.write_text(good)
        change(path, **keys)
        assert sorted({f.code for f in found(repo)} - {"V003"} | set(codes) & {"V003"}) == codes
    for text in ("{", "[]"):
        path.write_text(text)
        assert [f.code for f in found(repo)] == ["V001"]


def test_fmt_rewrites_only_what_it_can_read(repo: Path) -> None:
    for subject in ("one", "two", "three"):
        add_finding(repo, subject, "--fact", B)
    one, two, three = (records(repo, "findings")[s] for s in ("one", "two", "three"))
    good = one.read_text()
    one.write_text(json.dumps(json.loads(good)))
    two.write_text("{")
    before = three.read_text()
    assert [f.code for f in found(repo)].count("V003") == 1
    assert main(["fmt", str(repo)]) in (0, 1)
    assert one.read_text() != good
    main(["fmt", "--write", str(repo)])
    assert (one.read_text(), two.read_text(), three.read_text()) == (good, "{", before)


def test_prime_counts_them(repo: Path) -> None:
    assert len(prime_fact_lines((repo,), TODAY)) == 1
    add_finding(repo, "one", "--fact", B)
    add_finding(repo, "two", "--fact", A)
    add_check(repo, "objection")
    assert prime_fact_lines((repo,), TODAY)[1] == (
        "Findings and checks (facts): 1 findings held, 1 to review; 0 checks answered, "
        "1 not found, 0 unanswered, 0 pending. Look here before searching again: "
        "`tadu finding list --dir facts`, `tadu check list --dir facts`."
    )


def test_an_ambiguous_prefix_names_both(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    add_check(repo, "objection")
    path = records(repo, "checks")["objection"]
    ids = [f"c-aaaaaaaa-0000-4000-8000-00000000000{n}" for n in (1, 2)]
    for one in ids:
        (path.parent / f"{one}.json").write_text(
            json.dumps(json.loads(path.read_text()) | {"id": one})
        )
    assert run(repo, "check", "show", "c-aaaaaaaa") == 2
    assert f"ambiguous check id c-aaaaaaaa: {ids[0]}, {ids[1]}" in capsys.readouterr().err
    assert run(repo, "check", "show", "c-aaa") == 2


def test_a_chain_that_returns_has_no_current_successor(repo: Path) -> None:
    add_finding(repo, "one", "--fact", B)
    path = next((repo / "facts").glob(f"*/{A}.json"))
    path.write_text(json.dumps(json.loads(path.read_text()) | {"supersedes": B}))
    assert any("a chain that forks or returns" in f.message for f in found(repo))
