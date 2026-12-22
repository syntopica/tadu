"""Read one entry of the links folder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.parse_source_link import parse_source_link
from tadu.source_link_entry_problem import source_link_entry_problem
from tadu.source_link_error import SourceLinkError

if TYPE_CHECKING:
    from tadu.git_object_reader import GitObjectReader
    from tadu.source_link import SourceLink


def read_source_link_entry(reader: GitObjectReader, entry: str) -> SourceLink | str:
    """The link of one `ls-tree` line, or the reason it is not one."""
    meta, _, name = entry.partition("\t")
    mode, _, sha = meta.split()
    problem = source_link_entry_problem(mode, name)
    found = None if problem else reader.read(sha)
    if found is None:
        return problem or "git does not have its content"
    try:
        return parse_source_link(name, found[1].decode())
    except UnicodeDecodeError:
        return "not UTF-8"
    except SourceLinkError as error:
        return str(error)
