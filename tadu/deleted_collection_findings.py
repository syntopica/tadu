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


def deleted_collection_findings(top: Path, live: frozenset[str]) -> tuple[Finding, ...]:
    """One V007 per verified fact of a deleted collection that no live collection holds.

    A collection is deleted when a commit removed its manifest and none stands there now. Ids in
    `live` (every readable fact of the checkout) are skipped, so a moved collection is not a
    deletion. Shallow or unborn history gives nothing (each live collection reports V016 for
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
            first, later = verified_history(top, directory)
            offenders = history_offenders(first, later, {})
            found += [
                Finding(
                    "V007",
                    "error",
                    str(top / directory),
                    0,
                    f"verified fact {fact_id} changed at {where}",
                )
                for fact_id, where in offenders.items()
                if fact_id not in live
            ]
    except HistoryError as error:
        message = f"git history could not be read ({error}): the history check was skipped"
        return (Finding("V016", "warning", str(top), 0, message),)
    return tuple(found)
