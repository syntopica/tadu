from tadu.task_todo_folder import task_todo_folder


def test_every_folder_depth() -> None:
    assert task_todo_folder(".tadu/open/t-1.json") == ".tadu"
    assert task_todo_folder("apps/web/.tadu/closed/t-1.json") == "apps/web/.tadu"
    assert task_todo_folder(".tadu/archive/2025/t-1.json") == ".tadu"
    assert task_todo_folder(".tadu/archive/2025/11/t-1.json") == ".tadu"
    assert task_todo_folder("elsewhere/t-1.json") == "elsewhere"
    assert task_todo_folder("t-1.json") == "."
    assert task_todo_folder(".tadu/open/todo/t-1.json") == ".tadu/open/todo"
