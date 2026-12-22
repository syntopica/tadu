"""Read every link of a fetched workspace commit."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.git_object_reader import GitObjectReader
from tadu.read_source_link_entry import read_source_link_entry
from tadu.run_git import run_git
from tadu.shown_text import shown_text
from tadu.source_link import SourceLink
from tadu.source_link_folder import SOURCE_LINK_FOLDER

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip


def read_source_links(
    tip: RemoteTip,
) -> tuple[tuple[SourceLink, ...], tuple[tuple[str, str], ...]]:
    """The valid links by file name, and the name and reason of each entry that is not one.

    `tip` is the workspace's, `place` its folder. No source-links/ means no links.
    """
    folder = f"{tip.place}{SOURCE_LINK_FOLDER}"
    listing = ("ls-tree", "-z", "--full-tree", tip.commit, "--", folder)
    top = run_git(tip.root, listing, env=FETCHED_ENV)
    if not top:
        return (), ()
    mode, _, sha = top.partition("\t")[0].split()
    if mode != "040000":
        return (), ((SOURCE_LINK_FOLDER, "not a folder"),)
    entries = run_git(tip.root, ("ls-tree", "-z", sha), env=FETCHED_ENV).split("\0")[:-1]
    valid: list[SourceLink] = []
    invalid: list[tuple[str, str]] = []
    with GitObjectReader(tip.root, env=FETCHED_ENV) as reader:
        for entry in sorted(entries, key=lambda line: line.partition("\t")[2]):
            found = read_source_link_entry(reader, entry)
            if isinstance(found, SourceLink):
                valid.append(found)
            else:
                invalid.append((shown_text(entry.partition("\t")[2]), found))
    return tuple(valid), tuple(invalid)
