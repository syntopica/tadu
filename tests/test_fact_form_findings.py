import json
from pathlib import Path

from fact_context import fact_context
from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.fact_file import FactFile
from tadu.fact_form_findings import fact_form_findings


def run(tmp_path: Path, file: FactFile, text: str) -> list[tuple[str, str]]:
    collection, _, _ = fact_context(tmp_path, [])
    assert file.data is not None
    return [(f.code, f.severity) for f in fact_form_findings(file, file.data, text, collection)]


def test_clean(tmp_path: Path) -> None:
    _, files, _ = fact_context(tmp_path, [sealed_fact(A)])
    assert run(tmp_path, files[0], files[0].path.read_text()) == []


def test_file_name_differs_from_id(tmp_path: Path) -> None:
    _, files, _ = fact_context(tmp_path, [sealed_fact(A)])
    moved = files[0].path.rename(tmp_path / "closed" / "other.json")
    file = FactFile(moved, "closed", files[0].data, None)
    assert run(tmp_path, file, moved.read_text()) == [("V004", "error")]


def test_wrong_folder_for_its_state(tmp_path: Path) -> None:
    _, files, _ = fact_context(tmp_path, [sealed_fact(A)])
    file = FactFile(files[0].path, "open", files[0].data, None)
    assert run(tmp_path, file, files[0].path.read_text()) == [("V004", "error")]


def test_layout_is_v003_and_names_the_fix_only_when_fmt_can_apply_it(tmp_path: Path) -> None:
    item = sealed_fact(A)
    collection, files, _ = fact_context(tmp_path, [item])
    path = files[0].path
    file = FactFile(path, "closed", item, None)
    messages = [f.message for f in fact_form_findings(file, item, json.dumps(item), collection)]
    assert messages == ["not in canonical form; run tadu fmt"]
    lossy = {**item, "notes": []}
    messages = [f.message for f in fact_form_findings(file, lossy, json.dumps(lossy), collection)]
    assert "leaves it alone" in messages[0]
