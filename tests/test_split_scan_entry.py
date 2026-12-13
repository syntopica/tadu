from tadu.split_scan_entry import split_scan_entry


def test_rooted_and_plain_entries() -> None:
    assert split_scan_entry("archive:reports/**/*.md") == ("archive", "reports/**/*.md")
    assert split_scan_entry("my_root-2:x.md") == ("my_root-2", "x.md")
    assert split_scan_entry("reports/**/*.md") == (None, "reports/**/*.md")
    assert split_scan_entry("reports/a:b.md") == (None, "reports/a:b.md")
    assert split_scan_entry(":x.md") == (None, ":x.md")
