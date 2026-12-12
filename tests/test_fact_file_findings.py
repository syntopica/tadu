import json
from datetime import date
from pathlib import Path

from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_tree import fact
from sealed_fact import sealed_fact

from tadu.build_fact_index import build_fact_index
from tadu.fact_file_findings import fact_file_findings
from tadu.read_fact_files import read_fact_files


def fid(n: int) -> str:
    return f"f-{n:08x}-0000-4000-8000-000000000000"


def test_every_per_file_code_from_a_minimal_broken_fixture(tmp_path: Path) -> None:
    facts = [
        sealed_fact(fid(1), subject="clean"),
        fact(fid(2), subject="seal", title="Changed"),
        sealed_fact(fid(3), subject="invalid", title=""),
        sealed_fact(fid(4), subject="newer", tadu=3),
        claimed_fact(fid(5), subject="old", created="2026-11-01", supersedes=fid(99)),
        sealed_fact(fid(6), subject="two"),
        sealed_fact(fid(7), subject="two"),
        sealed_fact(fid(8), subject="secret", notes=["-----BEGIN RSA PRIVATE KEY-----"]),
        sealed_fact(fid(9), subject="topic", topic="elsewhere"),
        sealed_fact(fid(10), subject="null", value=None),
        sealed_fact(fid(11), subject="trip", tripwires=["(open"]),
        fact(fid(12), subject="algo", seal="blake3:ab"),
        sealed_fact(fid(13), subject="dup"),
        sealed_fact(fid(14), subject="rename"),
    ]
    collection, _, _ = fact_context(tmp_path, facts)
    (tmp_path / "closed" / f"{fid(2)}.json").write_text(json.dumps(facts[1]))
    (tmp_path / "closed" / f"{fid(14)}.json").rename(tmp_path / "closed" / f"{fid(15)}.json")
    (tmp_path / "open").mkdir(exist_ok=True)
    (tmp_path / "open" / f"{fid(13)}.json").write_text(
        (tmp_path / "closed" / f"{fid(13)}.json").read_text()
    )
    files = read_fact_files(collection)
    index = build_fact_index((collection,))
    found = fact_file_findings(collection, files, index, date(2026, 12, 12))
    got = sorted({(f.code, int(Path(f.path).stem[2:10], 16)) for f in found})
    assert got == [
        ("V001", 3),
        ("V002", 4),
        ("V003", 2),
        ("V004", 13),
        ("V004", 15),
        ("V005", 9),
        ("V006", 2),
        ("V010", 12),
        ("V011", 5),
        ("V012", 6),
        ("V012", 7),
        ("V014", 5),
        ("V015", 8),
        ("V017", 10),
        ("V018", 13),
        ("V021", 11),
    ]
