"""Run a program to completion, within a time limit and an output limit."""

from __future__ import annotations

import subprocess
import threading
import time
from contextlib import suppress
from functools import partial
from typing import TYPE_CHECKING, cast

from tadu.collect_stream import collect_stream
from tadu.feed_stream import feed_stream
from tadu.finished_program import FinishedProgram
from tadu.program_error import ProgramError
from tadu.stop_program import stop_program

if TYPE_CHECKING:
    from collections.abc import Mapping
    from io import BufferedReader
    from pathlib import Path
    from typing import IO


def run_program(  # noqa: PLR0913 - the callers' contract: two limits and an environment
    argv: tuple[str, ...],
    cwd: Path,
    data: bytes = b"",
    *,
    seconds: float,
    limit: int = 1_048_576,
    env: Mapping[str, str] | None = None,
) -> FinishedProgram:
    """Run `argv` in `cwd` without a shell, given `data` on standard input.

    `seconds` covers the whole call, so a child that keeps a pipe open counts too.
    ProgramError when it cannot start, runs out of time or writes more than `limit` bytes.
    """
    pipe = subprocess.PIPE
    try:
        # a new session: its group can be ended whole, and nothing in it can ask on the terminal
        process = subprocess.Popen(  # noqa: S603 - no shell; the caller names the program
            argv, cwd=cwd, env=env, stdin=pipe, stdout=pipe, stderr=pipe, start_new_session=True
        )
    except (OSError, ValueError) as error:
        msg = f"cannot run {argv[0]}: {error}"
        raise ProgramError(msg) from error
    out, err, stop = bytearray(), bytearray(), partial(stop_program, process)
    pumps = [
        threading.Thread(target=target, args=args, daemon=True)
        for target, args in (
            (collect_stream, (cast("BufferedReader", process.stdout), out, limit, stop)),
            (collect_stream, (cast("BufferedReader", process.stderr), err, limit, stop)),
            (feed_stream, (cast("IO[bytes]", process.stdin), data)),
        )
    ]
    late = True
    try:
        end = time.monotonic() + seconds
        for pump in pumps:
            pump.start()
        for pump in pumps:
            pump.join(max(0.0, end - time.monotonic()))
        if not any(pump.is_alive() for pump in pumps):
            with suppress(subprocess.TimeoutExpired):
                process.wait(max(0.0, end - time.monotonic()))
                late = False
    finally:
        if late:
            stop()
            process.wait()
    if max(len(out), len(err)) > limit:
        msg = f"{argv[0]} wrote more than {limit} bytes"
        raise ProgramError(msg, flooded=True)
    if late:
        msg = f"{argv[0]}: no answer within {seconds:g} second{'' if seconds == 1 else 's'}"
        raise ProgramError(msg)
    return FinishedProgram(process.returncode, bytes(out), bytes(err))
