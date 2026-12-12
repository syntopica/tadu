"""Where each committed verified fact first stopped matching."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_normal_form import fact_normal_form

if TYPE_CHECKING:
    from tadu.verified_version import VerifiedVersion

WORKING_TREE = "working tree"


def history_offenders(
    first: dict[str, VerifiedVersion],
    later: tuple[tuple[str, str, bytes | None], ...],
    working: dict[str, dict[str, object]],
    unchecked: frozenset[str] = frozenset(),
) -> dict[str, str]:
    """Id to the first commit that changed, dropped or reopened it, or `working tree`.

    An id in `unchecked` is not compared with the working tree.
    """
    offenders: dict[str, str] = {}
    for commit, fact_id, form in later:
        if fact_id not in offenders and form != first[fact_id].normal_form:
            # keys: guarded by `fact_id not in offenders`
            offenders[fact_id] = commit
    for fact_id, version in first.items():
        now = working.get(fact_id)
        if (
            fact_id not in offenders
            and fact_id not in unchecked
            and (now is None or fact_normal_form(now) != version.normal_form)
        ):
            # keys: guarded by `fact_id not in offenders`
            offenders[fact_id] = WORKING_TREE
    return offenders
