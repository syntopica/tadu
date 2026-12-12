"""V007 for verified facts that vanished with a collection whose manifest was deleted."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST
from tadu.finding import Finding
from tadu.history_error import HistoryError
from tadu.history_offenders import history_offenders
from tadu.history_unavailable import history_unavailable
from tadu.run_git import run_git
from tadu.verified_history import verified_history

if TYPE_CHECKING:
    from pathlib import Path


def deleted_collection_findings(
    top: Path, live: dict[str, tuple[str, dict[str, object]]]
) -> tuple[Finding, ...]:
    """One V007 per verified fact of a deleted collection that is gone or changed since.

    A collection is deleted when a commit removed its manifest and none stands there now. `live`
    maps every readable fact of the checkout to its file path and record: a moved collection is
    compared with the form it was verified in, so a move is no deletion but a move plus an edit
    is V007 on the live file. Shallow or unborn history gives nothing (each live collection reports V016 for
    itself); history git cannot read gives one V016 for the checkout.
    """
    spec = ("log", "-z", "--full-history", "--diff-filter=D", "--no-renames", "--name-only")
    try:
        if history_unavailable(top):
            return ()
        names = run_git(
            top, (*spec, "--relative", "--format=", "HEAD", "--", f":(glob)**/{FACT_MANIFEST}")
        )
        found: list[Finding] = []
        for name in sorted({n for n in names.split("\0") if n.strip()}):
            directory = PurePosixPath(name.strip()).parent.as_posix()
            if (top / directory / FACT_MANIFEST).exists():
                continue
            first, history = verified_history(top, directory)
            # a live id leaving this directory is a move: only an edit there or now counts
            later = tuple(e for e in history if e[2] is not None or e[1] not in live)
            offenders = history_offenders(first, later, {i: r for i, (_, r) in live.items()})
            found += [
                Finding(
                    "V007",
                    "error",
                    live[fact_id][0] if fact_id in live else str(top / directory),
                    0,
                    f"verified fact {fact_id} changed at {where}",
                )
                for fact_id, where in offenders.items()
            ]
    except HistoryError as error:
        message = f"git history could not be read ({error}): the history check was skipped"
        return (Finding("V016", "warning", str(top), 0, message),)
    return tuple(found)
