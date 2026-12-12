import json
import shutil
from pathlib import Path

from fact_collection_at import fact_collection_at
from fact_history_repo import E, F, HistoryRepo, fact_file
from git_repo import commit, git, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B, C, D
from working_facts import working_facts
from write_files import write_files

from tadu.fact_history_findings import fact_history_findings


def messages(repo: Path) -> dict[str, str]:
    found = fact_history_findings(repo, fact_collection_at(repo), working_facts(repo))
    assert {(f.code, f.severity) for f in found} == {("V007", "error")}
    return {f.message.split()[2]: f.message.rsplit(" at ", 1)[1] for f in found}


def test_each_way_a_verified_fact_changes(shared_history_repo: HistoryRepo) -> None:
    repo = shared_history_repo
    found = messages(repo.root)
    assert found == {A: "working tree", B: repo.edit, C: repo.last, D: repo.last}
    assert E not in found
    assert F not in found


def test_deleting_the_whole_collection(shared_history_repo: HistoryRepo, tmp_path: Path) -> None:
    root = tmp_path / "copy"
    shutil.copytree(shared_history_repo.root, root)
    collection = fact_collection_at(root)
    git(root, "stash", "-u", "-q")
    gone = commit(root, {f"facts/closed/{E}.json": "", f"facts/closed/{B}.json": ""}, "drop")
    found = fact_history_findings(root, collection, {})
    where = {f.message.split()[2]: f.message.rsplit(" at ", 1)[1] for f in found}
    assert where[E] == gone
    assert where[B] == shared_history_repo.edit


def test_a_shallow_clone_gets_one_v016(shared_history_repo: HistoryRepo, tmp_path: Path) -> None:
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--depth", "1", f"file://{shared_history_repo.root}", str(clone))
    found = fact_history_findings(clone, fact_collection_at(clone), {})
    assert [(f.code, f.severity) for f in found] == [("V016", "warning")]


def test_a_collection_never_committed_gets_one_v016(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"README": "x"}, "elsewhere")
    write_files(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A)})
    found = fact_history_findings(root, fact_collection_at(root), working_facts(root))
    assert [f.code for f in found] == ["V016"]


def test_a_retyped_predicate_is_k003(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A)}, "verify")
    retyped = {**MANIFEST, "predicates": {"letter-received": {"value": "text"}}}
    commit(root, {"facts/tadu-facts.json": json.dumps(retyped)}, "retype")
    found = fact_history_findings(root, fact_collection_at(root), working_facts(root))
    assert [(f.code, f.severity) for f in found] == [("K003", "error")]
    assert "letter-received" in found[0].message
