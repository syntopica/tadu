import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.json_list_refusal import json_list_refusal


@pytest.mark.parametrize("value", ['["One.", "Two."]', ' ["One."]', "[]"])
def test_a_json_array_is_refused_with_the_form_that_works(value: str) -> None:
    said = json_list_refusal("notes", "=", value)
    assert said is not None
    assert said.endswith('use "notes=first" "notes+=second"')


@pytest.mark.parametrize("value", ["One.", "[docs] One.", "[x] Done", '{"a": 1}', "", "["])
def test_other_text_is_taken(value: str) -> None:
    assert json_list_refusal("notes", "=", value) is None


@pytest.mark.parametrize(("key", "operation"), [("title", "="), ("notes", "-=")])
def test_a_plain_field_and_a_removal_take_it(key: str, operation: str) -> None:
    assert json_list_refusal(key, operation, '["One."]') is None


def test_set_refuses_an_array_and_removes_one_already_stored(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    held = '["One.", "Two."]'
    root = task_backlog(tmp_path, [sample_task(1, notes=[held, "Kept."])])
    file = root / f".tadu/open/{sample_id(1)}.json"
    before = file.read_text()
    for change in (f"notes={held}", f"notes+={held}", f"labels={held}"):
        assert main(["set", sample_id(1), change, "--root", str(root), "--write"]) == 2
        assert "a JSON array is not split into entries" in capsys.readouterr().err
    assert file.read_text() == before
    assert main(["set", sample_id(1), f"notes-={held}", "--root", str(root), "--write"]) == 0
    assert json.loads(file.read_text())["notes"] == ["Kept."]
