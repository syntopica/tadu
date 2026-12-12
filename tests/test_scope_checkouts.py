from pathlib import Path

from git_repo import git_repo

from tadu.scope import Scope
from tadu.scope_checkouts import scope_checkouts


def test_each_checkout_once_and_none_outside_git(tmp_path: Path) -> None:
    repo = git_repo(tmp_path / "repo")
    (repo / "sub").mkdir()
    plain = tmp_path / "plain"
    plain.mkdir()
    scope = Scope((str(repo), str(repo / "sub"), str(plain), str(tmp_path / "missing")))
    assert scope_checkouts(scope) == (repo.resolve(),)
