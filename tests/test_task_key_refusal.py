import pytest

from tadu.task_key_refusal import task_key_refusal


@pytest.mark.parametrize(
    ("key", "value", "why"),
    [
        ("closed", "2026-12-01", "closed: set by tadu itself"),
        ("titel", "Pay", "titel: not a task key"),
        ("state", "done", "state: use tadu close to close a task"),
        ("state", "blocked", None),
        ("x-team", "", None),
    ],
)
def test_keys_tadu_set_leaves_alone(key: str, value: str, why: str | None) -> None:
    assert task_key_refusal(key, value) == why
