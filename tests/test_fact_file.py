from pathlib import Path

from tadu.fact_file import FactFile


def test_fields() -> None:
    file = FactFile(Path("open/a.json"), "open", None, "bad")
    assert (file.folder, file.data, file.problem) == ("open", None, "bad")
