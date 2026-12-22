from pathlib import Path

import pytest
from git_repo import commit, git
from remote_workspace import remote_workspace
from sample_link import LINK

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.readable_source_links import readable_source_links
from tadu.source_link_error import SourceLinkError
from tadu.source_link_text import source_link_text


def test_the_links_or_the_names_of_the_bad_files(tmp_path: Path) -> None:
    _, clone = remote_workspace(tmp_path)
    commit(clone, {f"source-links/{LINK.name}": source_link_text(LINK)}, "Link")
    git(clone, "push", "-q", "origin", "main")
    assert readable_source_links(fetch_remote_tip(clone)) == (LINK,)
    commit(clone, {"source-links/.gitkeep": "keep\n", "source-links/x.json": "{"}, "Bad")
    git(clone, "push", "-q", "origin", "main")
    with pytest.raises(SourceLinkError, match=r"\.gitkeep.*x\.json"):
        readable_source_links(fetch_remote_tip(clone))
