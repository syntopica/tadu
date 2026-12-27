import pytest

from tadu.check_closing_texts import check_closing_texts
from tadu.task_command_error import TaskCommandError


def test_text_can_become_notes() -> None:
    check_closing_texts({"closed": "2026-11-20", "result": "Done."})


@pytest.mark.parametrize("key", ["closed", "result", "resolution", "duplicate_of", "superseded_by"])
def test_anything_else_is_named(key: str) -> None:
    with pytest.raises(TaskCommandError, match=f"^{key} holds something other than text"):
        check_closing_texts({key: ["Kept?"]})
