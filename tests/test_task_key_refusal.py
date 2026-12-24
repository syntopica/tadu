import pytest

from tadu.task_key_refusal import task_key_refusal


@pytest.mark.parametrize(
    ("key", "value", "why"),
    [
        ("closed", "2026-12-01", "closed: set by tadu itself"),
        ("titel", "Pay", "titel: not a task key"),
        ("state", "blocked", None),
        ("x-team", "", None),
    ],
)
def test_keys_tadu_set_leaves_alone(key: str, value: str, why: str | None) -> None:
    assert task_key_refusal(key, value) == why


@pytest.mark.parametrize("value", ["done", "cancelled"])
def test_set_does_not_close(value: str) -> None:
    assert task_key_refusal("state", value) == (
        "state: set cannot close a task; use tadu close --id ID with --evidence or --resolution"
    )


@pytest.mark.parametrize("value", ["pendng", "", "open"])
def test_a_state_that_does_not_exist_lists_the_ones_that_do(value: str) -> None:
    assert task_key_refusal("state", value) == (
        f"state: {value!r} is not one of pending, in_progress, blocked"
    )
