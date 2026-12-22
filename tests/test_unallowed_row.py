import argparse
from pathlib import Path

from sample_link import LINK

from tadu.provider import Provider
from tadu.unallowed_row import unallowed_row


def test_only_write_in_a_listed_workspace_goes_on(tmp_path: Path) -> None:
    providers = {"mail": Provider("mail", ("x",), (tmp_path,))}

    def said(*, write: bool, folder: Path) -> str | None:
        args = argparse.Namespace(write=write, workspace=str(folder))
        row = unallowed_row(args, LINK, providers)
        return None if row is None else row.detail

    assert "add --write" in str(said(write=False, folder=tmp_path))
    for write in (False, True):
        assert "not in `auto`" in str(said(write=write, folder=tmp_path / "other"))
    assert said(write=True, folder=tmp_path) is None
