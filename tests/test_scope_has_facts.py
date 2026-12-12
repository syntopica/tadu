from pathlib import Path

from git_repo import git_repo
from golden_fact_only_repo import fact_only_repo

from tadu.scope import Scope
from tadu.scope_has_facts import scope_has_facts


def test_true_only_for_a_checkout_with_a_collection(tmp_path: Path) -> None:
    with_facts = fact_only_repo(tmp_path / "with")
    without = git_repo(tmp_path / "without")
    assert scope_has_facts(Scope((str(with_facts),)))
    assert scope_has_facts(Scope((str(without), str(with_facts))))
    assert not scope_has_facts(Scope((str(without),)))
