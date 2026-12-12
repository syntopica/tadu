from datetime import date
from pathlib import Path

import pytest
from sample_fact_tree import A, B, C, fact, tree

from tadu.print_similar_facts import print_similar_facts


def test_same_subject_and_predicate_of_any_state(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    facts = [fact(A), fact(B, state="dropped"), fact(C, subject="other")]
    new = fact(C, state="claimed")
    print_similar_facts(tree(tmp_path, facts), new, date(2026, 12, 12))
    assert capsys.readouterr().out.splitlines() == [
        f'similar: {A} current value="2026-03-14" as_of=2026-03-14',
        f'similar: {B} dropped value="2026-03-14" as_of=2026-03-14',
    ]


def test_nothing_similar_prints_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    print_similar_facts(tree(tmp_path, [fact(A)]), fact(B, subject="x"), date(2026, 12, 12))
    assert capsys.readouterr().out == ""
