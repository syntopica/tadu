from dataclasses import replace
from pathlib import Path

import pytest
from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_collection import sample_fact_collection
from sample_fact_tree import A, B, fact
from sealed_fact import sealed_fact

from tadu.supersede_target_problem import supersede_target_problem

MISSING = "f-00000000-0000-4000-8000-000000000000"


@pytest.mark.parametrize(
    ("old", "target", "expected"),
    [
        (sealed_fact(A), A, None),
        (sealed_fact(A), MISSING, "does not exist"),
        (claimed_fact(A), A, "not a verified"),
        (sealed_fact(A, subject="other"), A, "another subject"),
        (
            sealed_fact(A, predicate="rent", value={"amount": "1", "currency": "EUR"}),
            A,
            "another subject or predicate",
        ),
    ],
)
def test_the_first_defect(
    tmp_path: Path, old: dict[str, object], target: str, expected: str | None
) -> None:
    collection, _, index = fact_context(tmp_path, [old])
    problem = supersede_target_problem(fact(B), target, collection, index)
    assert (problem is None) if expected is None else (expected in str(problem))


def test_another_collection(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    _, _, index = fact_context(tmp_path / "a", [sealed_fact(A)])
    other = replace(sample_fact_collection(), directory=tmp_path / "b")
    assert "another collection" in str(supersede_target_problem(fact(B), A, other, index))
