"""Where each committed verified fact first stopped matching."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.working_fact_differs import working_fact_differs

if TYPE_CHECKING:
    from tadu.verified_version import VerifiedVersion

WORKING_TREE = "working tree"


def history_offenders(
    first: dict[str, VerifiedVersion],
    later: tuple[tuple[str, str, bytes | None], ...],
    working: dict[str, dict[str, object]],
) -> dict[str, str]:
    """Id to the first commit that changed, dropped or reopened it, or `working tree`.

    A working record from a newer tadu is compared without its `tadu` key, so a version bump
    alone is no change but any other difference is.
    """
    offenders: dict[str, str] = {}
    for commit, fact_id, form in later:
        if fact_id not in offenders and form != first[fact_id].normal_form:
            # keys: guarded by `fact_id not in offenders`
            offenders[fact_id] = commit
    for fact_id, version in first.items():
        now = working.get(fact_id)
        if fact_id not in offenders and (
            now is None or working_fact_differs(now, version.normal_form)
        ):
            # keys: guarded by `fact_id not in offenders`
            offenders[fact_id] = WORKING_TREE
    return offenders
