from argparse import Namespace
from dataclasses import replace
from pathlib import Path

from settle_workspace import settle_workspace
from source_state import source_state

from tadu.complete_link import complete_link


def test_only_the_link_the_run_read_is_completed(tmp_path: Path) -> None:
    work = settle_workspace(tmp_path)
    args = Namespace(workspace=str(work.root), no_config=False)
    (link,) = work.links()
    seen: set[tuple[str, str]] = set()
    row = complete_link(args, replace(link, revision="r0"), seen, {})
    assert (row.code, row.person) == ("held", True)
    assert "changed during this run" in row.detail
    assert source_state(work) == "open"
    row = complete_link(args, link, seen, {})
    assert (row.code, row.person) == ("completed", False)
    assert source_state(work) == "completed"
    assert complete_link(args, link, seen, {}).code == "settled"
    assert seen == set()
