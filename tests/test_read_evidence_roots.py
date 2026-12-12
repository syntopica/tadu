from pathlib import Path

import pytest

from tadu.read_evidence_roots import read_evidence_roots


def test_a_root_is_a_path_with_the_home_expanded() -> None:
    problems: list[str] = []
    assert read_evidence_roots({"a": "~/x", "b": "rel"}, problems) == {
        "a": Path("~/x").expanduser(),
        "b": Path("rel"),
    }
    assert problems == []


@pytest.mark.parametrize(
    ("text", "fragment"),
    [
        ("", "must not be empty"),
        (" ", "must not be empty"),
        ("a\0b", "NUL"),
        ("~nosuchuser_tadu/x", "home directory"),
    ],
)
def test_a_bad_root_is_a_problem_and_is_dropped(text: str, fragment: str) -> None:
    problems: list[str] = []
    assert read_evidence_roots({"a": text}, problems) == {}
    assert len(problems) == 1
    assert problems[0].startswith("evidence_roots.a: ")
    assert fragment in problems[0]
