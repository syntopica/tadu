from tadu.task_places import task_places


def test_open_task() -> None:
    assert task_places(".tadu/open/t-1.json", ()) == (
        ".tadu/open/t-1.json",
        ".tadu/closed/t-1.json",
        "todo/open/t-1.json",
        "todo/closed/t-1.json",
    )


def test_closed_task_and_its_archive_folders() -> None:
    inside = ("open", "closed", "archive/2025", "archive/2025/03")
    assert task_places("app/todo/archive/2025/03/t-1.json", ("2025-03-09",)) == (
        *(f"app/.tadu/{folder}/t-1.json" for folder in inside),
        *(f"app/todo/{folder}/t-1.json" for folder in inside),
    )


def test_a_file_put_elsewhere_by_hand() -> None:
    assert task_places(".tadu/archive/2024/t-1.json", ("2025-03-09",))[-1] == (
        ".tadu/archive/2024/t-1.json"
    )
