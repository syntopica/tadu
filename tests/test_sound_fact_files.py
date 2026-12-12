from pathlib import Path

from fact_context import fact_context
from sample_fact_tree import A, B, C
from sealed_fact import sealed_fact

from tadu.read_fact_files import read_fact_files
from tadu.sound_fact_files import sound_fact_files


def test_only_files_the_per_fact_checks_apply_to(tmp_path: Path) -> None:
    facts = [sealed_fact(A), sealed_fact(B, tadu=3), sealed_fact(C, title="")]
    collection, _, _ = fact_context(tmp_path, facts)
    (tmp_path / "open").mkdir()
    (tmp_path / "open" / "broken.json").write_text("{")
    files = read_fact_files(collection)
    sound = sound_fact_files(files, collection)
    assert [data["id"] for _, data in sound] == [A]
