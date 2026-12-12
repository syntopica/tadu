import json
from pathlib import Path

from git_repo import commit, git_repo
from sample_fact_tree import A, B, fact

from tadu.fact_normal_form import fact_normal_form
from tadu.git_object_reader import GitObjectReader
from tadu.history_facts import HistoryFacts


def test_only_parsable_json_files_of_the_state_folders_count(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    good = fact(A, subject="a")
    files = {
        f"facts/closed/{A}.json": json.dumps(good),
        "facts/open/broken.json": "{",
        "facts/open/list.json": "[]",
        "facts/open/noid.json": "{}",
        "facts/open/notes.txt": "x",
        "facts/other/x.json": json.dumps(fact(B)),
        "facts/tadu-facts.json": "{}",
    }
    sha = commit(root, files, "mixed")
    with GitObjectReader(root) as reader:
        facts = HistoryFacts(reader, "facts", len(sha) // 2)
        assert facts.at(sha) == {A: ("verified", fact_normal_form(good))}
        assert facts.at(sha) == facts.at(sha)
        assert HistoryFacts(reader, "nowhere", len(sha) // 2).at(sha) == {}
