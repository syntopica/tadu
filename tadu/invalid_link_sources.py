"""Say which source each invalid entry of source-links/ is about, when that can be read."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.git_object_reader import GitObjectReader
from tadu.named_source import named_source
from tadu.read_source_link_entry import read_source_link_entry
from tadu.run_git import run_git
from tadu.source_link import SourceLink
from tadu.source_link_folder import SOURCE_LINK_FOLDER

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip


def invalid_link_sources(tip: RemoteTip) -> dict[str, str | None]:
    """By `ls-tree` line, which changes with the content; None when the source cannot be read."""
    folder = f"{tip.place}{SOURCE_LINK_FOLDER}/"
    listing = ("ls-tree", "-z", "--full-tree", tip.commit, "--", folder)
    entries = run_git(tip.root, listing, env=FETCHED_ENV).split("\0")[:-1]
    found: dict[str, str | None] = {}
    with GitObjectReader(tip.root, fetched=True) as reader:
        for entry in entries:
            if not isinstance(read_source_link_entry(reader, entry), SourceLink):
                _, kind, sha = entry.partition("\t")[0].split()
                # a submodule names a commit of another repository, which git does not have here
                blob = reader.read(sha) if kind == "blob" else None
                # keys: a tree has each name once
                found[entry] = None if blob is None else named_source(blob[1])
    return found
