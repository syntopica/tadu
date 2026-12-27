from tadu.task_places import task_places


def test_both_folders_and_every_archive_folder() -> None:
    assert task_places("app/.tadu/open/t-1.json") == (
        ":(literal)app/.tadu/open/t-1.json",
        ":(literal)app/.tadu/closed/t-1.json",
        ":(glob)app/.tadu/archive/**/t-1.json",
        ":(literal)app/todo/open/t-1.json",
        ":(literal)app/todo/closed/t-1.json",
        ":(glob)app/todo/archive/**/t-1.json",
        ":(literal)app/.tadu/open/t-1.json",
    )


def test_a_folder_name_is_no_pattern() -> None:
    assert ":(glob)a[*]/.tadu/archive/**/t-1.json" in task_places("a*/todo/open/t-1.json")
