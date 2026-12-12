from tadu.read_glob_list import read_glob_list


def test_valid_globs() -> None:
    problems: list[str] = []
    assert read_glob_list(["a/**/*.md"], "scan", problems) == ("a/**/*.md",)
    assert problems == []


def test_bad_shapes_and_globs() -> None:
    problems: list[str] = []
    assert read_glob_list("a", "scan", problems) == ()
    assert read_glob_list([1, "/abs", "../up"], "scan_exclude", problems) == ()
    assert problems == [
        "scan: must be a list of globs",
        "scan_exclude[0]: must be a relative glob without `..`",
        "scan_exclude[1]: must be a relative glob without `..`",
        "scan_exclude[2]: must be a relative glob without `..`",
    ]
