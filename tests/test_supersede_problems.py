from dataclasses import replace
from pathlib import Path

from sample_fact_tree import A, B, C, D, fact, tree

from tadu.build_fact_index import build_fact_index
from tadu.supersede_problems import supersede_problems


def problems(
    tmp_path: Path, facts: list[dict[str, object]], new: dict[str, object]
) -> tuple[str, ...]:
    tmp_path.mkdir(exist_ok=True)
    collection = tree(tmp_path, [*facts, new])
    return supersede_problems(build_fact_index((collection,)), new)


def claimed(fact_id: str, **change: object) -> dict[str, object]:
    return fact(fact_id, state="claimed", **change)


def test_no_supersedes_is_fine(tmp_path: Path) -> None:
    assert problems(tmp_path, [], claimed(B)) == ()


def test_a_current_fact_may_be_superseded(tmp_path: Path) -> None:
    assert problems(tmp_path, [fact(A)], claimed(B, supersedes=A)) == ()


def test_a_retraction_may_be_superseded_and_may_supersede(tmp_path: Path) -> None:
    old = fact(A, value=None)
    assert problems(tmp_path, [old], claimed(B, supersedes=A)) == ()
    assert problems(tmp_path / "x", [fact(C)], claimed(D, supersedes=C, value=None)) == ()


def test_an_unknown_target(tmp_path: Path) -> None:
    assert problems(tmp_path, [], claimed(B, supersedes=A)) == (f"supersedes: no fact {A}",)
    assert problems(tmp_path / "x", [], claimed(B, supersedes=5)) == ("supersedes: no fact 5",)


def test_another_subject_or_predicate(tmp_path: Path) -> None:
    out = problems(tmp_path, [fact(A)], claimed(B, supersedes=A, subject="office"))
    assert out == (f"supersedes: {A} has another subject or predicate",)


def test_a_claimed_or_already_superseded_target(tmp_path: Path) -> None:
    assert problems(tmp_path, [claimed(A)], claimed(B, supersedes=A)) == (
        f"supersedes: {A} is not current",
    )
    taken = [fact(A), fact(C, supersedes=A)]
    assert problems(tmp_path / "x", taken, claimed(B, supersedes=A)) == (
        f"supersedes: {A} is not current",
    )


def test_a_target_of_another_collection(tmp_path: Path) -> None:
    here, there = tmp_path / "here", tmp_path / "there"
    here.mkdir()
    there.mkdir()
    one = tree(here, [claimed(B, supersedes=A)])
    other = replace(tree(there, [fact(A)]), directory=there)
    new = claimed(B, supersedes=A)
    index = build_fact_index((one, other))
    assert supersede_problems(index, new) == (f"supersedes: {A} is in another collection",)
