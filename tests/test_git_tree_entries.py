from tadu.git_tree_entries import git_tree_entries


def test_each_entry_with_its_mode_name_and_id() -> None:
    data = b"100644 a b.json\0" + bytes([1, 2]) + b"40000 open\0" + bytes([255, 0])
    assert git_tree_entries(data, 2) == (("100644", "a b.json", "0102"), ("40000", "open", "ff00"))


def test_no_bytes_no_entries() -> None:
    assert git_tree_entries(b"", 20) == ()
