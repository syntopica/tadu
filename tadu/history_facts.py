"""The facts of a collection as a commit holds them."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.fact_normal_form import fact_normal_form
from tadu.git_tree_entries import git_tree_entries
from tadu.parse_strict_json import parse_strict_json

if TYPE_CHECKING:
    from tadu.git_object_reader import GitObjectReader

_TREE = "40000"
_BLOBS = ("100644", "100755")


class HistoryFacts:
    """Reads fact files at commits, parsing each blob and each state folder once."""

    def __init__(self, reader: GitObjectReader, directory: str, width: int) -> None:
        """`directory` is the collection's path from the checkout top; `width` the id bytes."""
        self._reader, self._directory, self._width = reader, directory, width
        self._blobs: dict[str, tuple[str, str, bytes] | None] = {}
        self._folders: dict[str, dict[str, tuple[str, bytes]]] = {}

    def at(self, commit: str) -> dict[str, tuple[str, bytes]]:
        """Every parsable fact under `open/` and `closed/` at `commit`, as id to (state, form)."""
        root = self._reader.read(f"{commit}:./{self._directory}")
        found: dict[str, tuple[str, bytes]] = {}
        if root is None:
            return found
        for mode, name, sha in git_tree_entries(root[1], self._width):
            if mode == _TREE and name in (FACT_OPEN, FACT_CLOSED):
                found.update(self._folder(sha))
        return found

    def _folder(self, sha: str) -> dict[str, tuple[str, bytes]]:
        if sha not in self._folders:
            tree = self._reader.read(sha)
            entries = git_tree_entries(tree[1], self._width) if tree else ()
            facts = [
                self._blob(blob)
                for mode, name, blob in entries
                if mode in _BLOBS and name.endswith(".json")
            ]
            # keys: ids are unique in a folder, each file being named by its id
            self._folders[sha] = {fid: (state, form) for fid, state, form in filter(None, facts)}
        return self._folders[sha]

    def _blob(self, sha: str) -> tuple[str, str, bytes] | None:
        if sha not in self._blobs:
            self._blobs[sha] = self._parse(sha)
        return self._blobs[sha]

    def _parse(self, sha: str) -> tuple[str, str, bytes] | None:
        blob = self._reader.read(sha)
        try:
            data = parse_strict_json(blob[1].decode()) if blob else None
        except ValueError:  # includes StrictJsonError and bad UTF-8: V001 covers the working tree
            return None
        if not isinstance(data, dict) or not isinstance(data.get("id"), str):
            return None
        return data["id"], str(data.get("state")), fact_normal_form(data)
