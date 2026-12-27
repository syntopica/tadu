import pytest

from tadu.task_key_problem import task_key_problem


@pytest.mark.parametrize(
    ("key", "why"),
    [
        ("t-00000001", None),
        ("T-5944CBE3", "task ids are lowercase: t-5944cbe3"),
        ("t-5944cbE3", "task ids are lowercase: t-5944cbe3"),
        ("k-1234567890", "a k- key names an item of a TODO.md backlog; give a task id"),
        (
            "shop:t-00000001",
            "give the id alone, and choose its repository with --repository",
        ),
        ("t-0000", "give a task id, or at least its first 10 characters"),
        ("Fix the login", "give a task id, or at least its first 10 characters"),
    ],
)
def test_what_is_wrong_with_a_key(key: str, why: str | None) -> None:
    assert task_key_problem(key) == why
