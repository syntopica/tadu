from tadu.layout_free_version import layout_free_version


def test_a_move_between_the_folders_is_the_same_version() -> None:
    old = layout_free_version(("app/todo/open/t-1.json", "{}"))
    assert old == layout_free_version(("app/.tadu/open/t-1.json", "{}")) == ("open/t-1.json", "{}")
    assert old != layout_free_version(("app/.tadu/closed/t-1.json", "{}"))
    assert layout_free_version(None) is None
