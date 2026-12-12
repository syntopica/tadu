from pathlib import Path

from fact_context import fact_context
from sample_fact_tree import A, B, C
from sealed_fact import sealed_fact

from tadu.fact_file_soundness import fact_file_soundness
from tadu.read_fact_files import read_fact_files


def test_readable_keeps_newer_versions_and_sound_drops_them(tmp_path: Path) -> None:
    collection, _, _ = fact_context(
        tmp_path, [sealed_fact(A), sealed_fact(B, tadu=3), sealed_fact(C, title="")]
    )
    (tmp_path / "open").mkdir()
    (tmp_path / "open" / "cut.json").write_text('{"id"')
    files = read_fact_files(collection)
    readable, sound = fact_file_soundness(files, collection)
    assert [data["id"] for _, data in readable] == [A, B]
    assert [data["id"] for _, data in sound] == [A]
