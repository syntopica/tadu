import json
from pathlib import Path

from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.set_array_refusal import set_array_refusal


def test_the_first_array_is_refused() -> None:
    assert set_array_refusal(["due=", "not a change", "notes+=One."]) is None
    said = set_array_refusal(["due=", 'labels=["a"]'])
    assert said is not None
    assert said.startswith("labels: a JSON array")


def test_a_note_of_mark_may_look_like_an_array(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    argv = ["mark", str(root), "--id", sample_id(1), "--state", "pending", "--note", "[2]"]
    assert main([*argv, "--write"]) == 0
    file = root / f".tadu/open/{sample_id(1)}.json"
    assert json.loads(file.read_text())["notes"][-1] == "[2]"


def test_a_link_and_a_path_keep_their_commas(tmp_path: Path) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    link, path = "https://example.com/a?at=1,2", "data/a,b.csv"
    argv = ["set", sample_id(1), f"links+={link}", f"files={path}", "--root", str(root), "--write"]
    assert main(argv) == 0
    task = json.loads((root / f".tadu/open/{sample_id(1)}.json").read_text())
    assert (task["links"], task["files"]) == ([link], [path])
