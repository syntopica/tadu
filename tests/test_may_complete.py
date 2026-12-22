from pathlib import Path

from tadu.may_complete import may_complete
from tadu.provider import Provider


def test_only_a_listed_workspace_by_its_resolved_path(tmp_path: Path) -> None:
    listed = tmp_path / "work"
    listed.mkdir()
    (tmp_path / "other").mkdir()
    (tmp_path / "alias").symlink_to(listed)
    provider = Provider("mail", ("/bin/false",), (tmp_path / "alias",))
    assert may_complete(provider, listed)
    assert may_complete(provider, tmp_path / "other" / ".." / "work")
    assert not may_complete(provider, tmp_path / "other")
    assert not may_complete(provider, listed / "sub")
    assert not may_complete(Provider("mail", ("/bin/false",), ()), listed)
