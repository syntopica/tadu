import pytest

from tadu.task_command_error import TaskCommandError
from tadu.task_creator import task_creator


def test_the_option_wins_over_the_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TADU_ACTOR", "agent:lane")
    assert task_creator("ana") == "ana"
    assert task_creator(None) == "agent:lane"
    monkeypatch.delenv("TADU_ACTOR")
    assert task_creator(None) is None


def test_a_variable_that_names_nobody_is_named_in_the_refusal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TADU_ACTOR", "bad actor")
    with pytest.raises(TaskCommandError, match=r"^\$TADU_ACTOR 'bad actor' "):
        task_creator(None)
