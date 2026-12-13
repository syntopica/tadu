from pathlib import Path

from tadu.read_scan_roots import read_scan_roots


def test_rooted_entries_need_a_declared_root_and_a_valid_glob() -> None:
    problems: list[str] = []
    entries = ("plain/*.md", "archive:reports/*.md", "ghost:x.md", "archive:../up.md", "archive:")
    read_scan_roots(entries, "scan", {"archive": Path("/a")}, problems)
    assert problems == [
        "scan[2]: evidence root ghost is not defined",
        "scan[3]: must be a relative glob without `..`",
        "scan[4]: must be a relative glob without `..`",
    ]
