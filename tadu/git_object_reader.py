"""Read git objects through one `git cat-file --batch` process."""

from __future__ import annotations

import subprocess
from typing import IO, TYPE_CHECKING, Self, cast

from tadu.git_process import git_process

if TYPE_CHECKING:
    from pathlib import Path
    from types import TracebackType


class GitObjectReader:
    """One long-lived `cat-file --batch`: a request is a line, the reply a header and the bytes."""

    def __init__(self, root: Path) -> None:
        """Start git in `root`; HistoryError without git."""
        self._process = git_process(root, ("cat-file", "--batch"), errors=subprocess.DEVNULL)
        # both streams are piped by git_process
        self._stdin = cast("IO[bytes]", self._process.stdin)
        self._stdout = cast("IO[bytes]", self._process.stdout)

    def __enter__(self) -> Self:
        """The reader itself."""
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        """Close git's input and wait for it."""
        self._stdin.close()
        self._process.wait()
        self._stdout.close()

    def read(self, spec: str) -> tuple[str, bytes] | None:
        """The object's id and bytes for a revision spec such as `<commit>:<path>`; None when absent."""
        self._stdin.write(spec.encode() + b"\n")
        self._stdin.flush()
        header = self._stdout.readline()
        if header.endswith(b" missing\n"):
            return None
        name, _, size = header.split()
        data = self._stdout.read(int(size))
        self._stdout.read(1)
        return name.decode(), data
