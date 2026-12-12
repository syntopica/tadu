from pathlib import Path

from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_tree import A, B, C
from sealed_fact import sealed_fact

from tadu.fact_current_findings import fact_current_findings
from tadu.sound_fact_files import sound_fact_files


def run(tmp_path: Path, facts: list[dict[str, object]]) -> list[tuple[str, str]]:
    collection, files, index = fact_context(tmp_path, facts)
    found = fact_current_findings(sound_fact_files(files, collection), index)
    return [(f.code, Path(f.path).stem) for f in found]


def test_two_current_facts_on_one_subject_and_predicate(tmp_path: Path) -> None:
    assert run(tmp_path, [sealed_fact(A), sealed_fact(B)]) == [("V012", A), ("V012", B)]


def test_superseded_claimed_and_other_subjects_do_not_count(tmp_path: Path) -> None:
    facts = [
        sealed_fact(A),
        sealed_fact(B, supersedes=A),
        claimed_fact(C),
    ]
    assert run(tmp_path, facts) == []


def test_other_subjects_do_not_count(tmp_path: Path) -> None:
    assert run(tmp_path, [sealed_fact(A), sealed_fact(B, subject="other")]) == []
