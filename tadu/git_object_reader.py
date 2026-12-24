"""Read git objects through one `git cat-file --batch` process."""

from __future__ import annotations

import contextlib
import subprocess
from typing import IO, TYPE_CHECKING, Self, cast

from tadu.fetch_missing_object import fetch_missing_object
from tadu.fetched_env import FETCHED_ENV
from tadu.git_process import git_process
from tadu.history_error import HistoryError

if TYPE_CHECKING:
    from pathlib import Path
    from types import TracebackType

_HEADER_FIELDS = 3


class GitObjectReader:
    """One long-lived `cat-file --batch`: a request is a line, the reply a header and the bytes."""

    def __init__(self, root: Path, *, fetched: bool = False) -> None:
        """Start git in `root`; HistoryError without git.

        `fetched` is for a commit that came from the remote: replacements are off, and an
        object a partial clone lacks is fetched within a time limit, or is a HistoryError.
        """
        self._root, self._fetched = root, fetched
        self._start()

    def _start(self) -> None:
        """Start git."""
        env = FETCHED_ENV if self._fetched else None
        self._process = git_process(
            self._root, ("cat-file", "--batch"), errors=subprocess.DEVNULL, env=env
        )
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
        """Stop git."""
        self._stop()

    def _stop(self) -> None:
        """Close both pipes, stop git when it has not exited, and reap it."""
        try:
            with contextlib.suppress(OSError):
                self._stdin.close()
        finally:
            with contextlib.suppress(OSError):
                self._stdout.close()
            if self._process.poll() is None:
                self._process.kill()
            self._process.wait()

    def read(self, spec: str) -> tuple[str, bytes] | None:
        """The object's id and bytes for a revision spec such as `<commit>:<path>`; None when absent."""
        found = self._ask(spec)
        if found or not self._fetched or not fetch_missing_object(self._root, spec):
            return found
        found = self._ask(spec)
        if found is None:
            msg = f"git does not have {spec}"
            raise HistoryError(msg)
        return found

    def _ask(self, spec: str) -> tuple[str, bytes] | None:
        """Git's answer; None when it says the object is missing, or ends for lack of it."""
        try:
            self._stdin.write(spec.encode() + b"\n")
            self._stdin.flush()
            header = self._stdout.readline()
            if not header and self._fetched:
                # git 2.43 ends at an object it may not fetch; `read` finds out whether it did
                self._stop()
                self._start()
                return None
            if header.endswith(b" missing\n"):
                return None
            parts = header.split()
            if len(parts) != _HEADER_FIELDS or not parts[2].isdigit():
                msg = "git cat-file gave an unreadable answer"
                raise HistoryError(msg)
            data = self._stdout.read(int(parts[2]))
            self._stdout.read(1)
        except OSError as error:
            msg = f"git cat-file stopped: {error}"
            raise HistoryError(msg) from error
        if len(data) != int(parts[2]):
            msg = "git cat-file ended early"
            raise HistoryError(msg)
        return parts[0].decode(), data
