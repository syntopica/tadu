from pathlib import Path

from git_repo import commit, git_repo

from tadu.committed_predicate_type import committed_predicate_type


def test_the_type_a_commit_held_or_none(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    shapes = [
        '{"predicates": {"p": {"value": "date"}}}',
        "nope",
        "[]",
        '{"predicates": []}',
        '{"predicates": {"p": 1}}',
        '{"predicates": {"p": {"value": 3}}}',
    ]
    shas = [commit(root, {"facts/tadu-facts.json": text}, text) for text in shapes]
    got = [committed_predicate_type(root, sha, "facts", "p") for sha in shas]
    assert got == ["date", None, None, None, None, None]
    assert committed_predicate_type(root, shas[0], "other", "p") is None
    assert committed_predicate_type(root, shas[0], "facts", "q") is None
