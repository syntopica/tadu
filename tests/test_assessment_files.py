"""Opinions as files: doctor, fmt, and a settlement saved while fmt works."""

import json
import threading
from pathlib import Path

import pytest
from assessment_repo import ONE, TODAY, object_to, opine, opinions, said, settle
from record_repo import add_check, record_repo, records, run
from sample_fact_repo import CLAIMED
from sample_fact_tree import B
from with_slashes import with_slashes

from tadu.checkout_fact_findings import checkout_fact_findings
from tadu.cli import main
from tadu.fact_write_error import FactWriteError
from tadu.fmt_fact_files import fmt_fact_files
from tadu.read_json_folder import read_json_folder
from tadu.rewrite_fact_file import rewrite_fact_file


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return record_repo(tmp_path)


def codes(repo: Path) -> list[str]:
    found = checkout_fact_findings(repo, TODAY)
    return [f.code for f in found if "/assessments/" in with_slashes(f.path)]


def shuffle(path: Path) -> None:
    path.write_text(json.dumps(dict(reversed(json.loads(path.read_text()).items()))))


def written(repo: Path, **over: object) -> Path:
    one = object_to(repo, B, **over)
    return opinions(repo)[one]


def test_doctor_reports_damage_and_not_opinions(repo: Path) -> None:
    check = add_check(repo, "objection")
    one = object_to(repo, check)
    opine(repo, B)
    assert run(repo, "check", "set", check, "how+=Ask Ben", "--write") == 0
    assert codes(repo) == []
    path = opinions(repo)[one]
    good = path.read_text()
    for keys, found in (
        ({"of": "n-aaaaaaaa-0000-4000-8000-000000000001"}, ["A001"]),
        ({"verdict": "maybe"}, ["V001"]),
        ({"tadu": 3}, ["V002"]),
        ({"reason": ["-----BEGIN RSA PRIVATE KEY-----"]}, ["V015"]),
        ({"id": "a-aaaaaaaa-0000-4000-8000-000000000001"}, ["V004"]),
    ):
        path.write_text(json.dumps(json.loads(good) | keys, indent=2) + "\n")
        assert codes(repo) == found, keys
    path.write_text(good)
    shuffle(path)
    assert codes(repo) == ["V003"]
    records(repo, "checks")["objection"].write_text("{")
    assert codes(repo) == ["V003"]


def test_a_record_of_another_collection_is_not_held_here(repo: Path) -> None:
    one = object_to(repo, B)
    other = repo / "second"
    (other / "assessments").mkdir(parents=True)
    (other / "tadu-facts.json").write_text((repo / "facts" / "tadu-facts.json").read_text())
    opinions(repo)[one].rename(other / "assessments" / f"{one}.json")
    assert codes(repo) == ["A001"]


def test_fmt_rewrites_them(repo: Path) -> None:
    path = written(repo, confidence=0, independent=False)
    good = path.read_text()
    shuffle(path)
    assert path in fmt_fact_files(repo, write=True)
    assert path.read_text() == good
    assert path not in fmt_fact_files(repo, write=False)


@pytest.mark.parametrize("folder", ["assessments", "checks", "open"])
def test_a_change_saved_after_fmt_read_the_file_survives(
    repo: Path, monkeypatch: pytest.MonkeyPatch, folder: str
) -> None:
    add_check(repo, "objection")
    object_to(repo, CLAIMED)
    main(["fmt", "--write", str(repo)])
    path = min((repo / "facts" / folder).glob("*.json"))
    shuffle(path)
    saved = path.read_text().replace('"tadu": 2', '"x-team": 1, "tadu": 2')

    def read(directory: Path, name: str) -> object:
        files = read_json_folder(directory, name)
        if name == folder:
            path.write_text(saved)
        return files

    for module in ("read_fact_files", "read_record_files"):
        monkeypatch.setattr(f"tadu.{module}.read_json_folder", read)
    with pytest.raises(FactWriteError):
        fmt_fact_files(repo, write=True)
    assert path.read_text() == saved


def test_settle_waits_for_fmt_and_finds_its_text(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    one = object_to(repo, CLAIMED)
    shuffle(opinions(repo)[one])
    settling = threading.Thread(target=settle, args=(repo, one, "stands"))

    def rewrite(target: Path, text: str, before: str) -> None:
        if not settling.ident:
            settling.start()
            settling.join(0.3)
            assert settling.is_alive()  # it waits for the lock that fmt holds
        rewrite_fact_file(target, text, before)

    monkeypatch.setattr("tadu.fmt_record_files.rewrite_fact_file", rewrite)
    fmt_fact_files(repo, write=True)
    settling.join()
    assert json.loads(opinions(repo)[one].read_text())["settlement"][0]["as"] == "stands"
    assert ONE in said(repo, "assessment", "show", CLAIMED)[1]


def test_fmt_of_a_collection_takes_its_lock_once(repo: Path) -> None:
    path = written(repo)
    shuffle(path)
    assert main(["fmt", "--write", str(repo / "facts")]) == 0
    assert path not in fmt_fact_files(repo, write=False)


def test_a_file_with_windows_line_endings_is_left_or_rewritten_whole(repo: Path) -> None:
    path = written(repo)
    good = path.read_text()
    path.write_bytes(good.replace("\n", "\r\n").encode())
    assert path not in fmt_fact_files(repo, write=True)
    path.write_bytes(good.replace("\n", "\r\n").replace('  "tadu"', '"tadu"').encode())
    assert path in fmt_fact_files(repo, write=True)
    assert path.read_bytes() == good.encode()
