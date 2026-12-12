import json
from pathlib import Path

from fact_history_repo import HistoryRepo, fact_file
from git_repo import commit, git, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B, C, D

from tadu.verified_history import verified_history


def test_first_versions_and_later_observations(shared_history_repo: HistoryRepo) -> None:
    repo = shared_history_repo
    first, later = verified_history(repo.root, "facts")
    assert sorted(first) == sorted([A, B, C, D, "f-eeeeeeee-0000-4000-8000-000000000005"])
    assert {v.commit for v in first.values()} == {repo.first}
    seen = {(c, i): form for c, i, form in later}
    assert (repo.edit, B) in seen
    assert seen[(repo.last, C)] is None
    assert seen[(repo.last, B)] == first[B].normal_form
    reopened = seen[(repo.last, D)]
    assert reopened is not None
    assert json.loads(reopened)["state"] == "claimed"


def test_an_id_on_another_branch_is_not_a_deletion(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(
        root,
        {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A, "open", state="claimed")},
        "base",
    )
    git(root, "checkout", "-q", "-b", "x")
    commit(root, {f"facts/open/{A}.json": "", **fact_file(A)}, "verify A")
    git(root, "checkout", "-q", "main")
    commit(root, fact_file(B), "verify B on main")
    git(root, "merge", "-q", "--no-ff", "-m", "merge", "x")
    first, later = verified_history(root, "facts")
    assert sorted(first) == [A, B]
    assert all(form is not None for _, _, form in later)


def test_a_collection_no_commit_touches_has_no_history(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"other.txt": "x"}, "elsewhere")
    assert verified_history(root, "facts") == ({}, ())


def test_a_merge_that_drops_a_branch_fact_is_an_observation(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST)}, "base")
    git(root, "checkout", "-q", "-b", "x")
    commit(root, fact_file(B), "verify B")
    git(root, "checkout", "-q", "main")
    commit(root, fact_file(A), "verify A on main")
    git(root, "merge", "-q", "-s", "ours", "-m", "merge", "x")
    merge = git(root, "rev-parse", "HEAD").strip()
    first, later = verified_history(root, "facts")
    assert sorted(first) == [A, B]
    assert (merge, B, None) in later


def test_a_collection_at_the_top_of_the_repository(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"open/a.json": json.dumps({"id": A, "state": "verified"})}, "root")
    first, later = verified_history(root, ".")
    assert list(first) == [A]
    assert later == ()
