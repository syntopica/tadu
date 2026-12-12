from pathlib import Path

from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_tree import A, B
from sealed_fact import sealed_fact

from tadu.fact_duplicate_findings import fact_duplicate_findings
from tadu.read_fact_files import read_fact_files
from tadu.sound_fact_files import sound_fact_files


def test_an_id_in_both_folders_is_v018_on_each_file(tmp_path: Path) -> None:
    collection, files, _ = fact_context(tmp_path, [sealed_fact(A), claimed_fact(B)])
    (tmp_path / "open" / f"{A}.json").write_text((tmp_path / "closed" / f"{A}.json").read_text())
    sound = sound_fact_files(read_fact_files(collection), collection)
    found = fact_duplicate_findings(sound)
    assert [(f.code, f.severity, Path(f.path).parent.name) for f in found] == [
        ("V018", "error", "open"),
        ("V018", "error", "closed"),
    ]
    assert files


def test_no_duplicates_no_findings(tmp_path: Path) -> None:
    collection, files, _ = fact_context(tmp_path, [sealed_fact(A), claimed_fact(B)])
    assert fact_duplicate_findings(sound_fact_files(files, collection)) == ()
