"""The line `prime` prints about the findings and checks of a collection."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from tadu.finding_status import finding_status

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def prime_record_line(
    collection: FactCollection, where: str, index: RecordIndex, today: date
) -> str | None:
    """The counts by status and the commands that read them; None without any record."""
    findings = Counter(
        finding_status(index, i, today) for i, (c, _) in index.findings.items() if c is collection
    )
    checks = Counter(str(data["status"]) for c, data in index.checks.values() if c is collection)
    if not findings and not checks:
        return None
    return (
        f"Findings and checks ({where}): {findings['held']} findings held, "
        f"{findings['review']} to review; {checks['answered']} checks answered, "
        f"{checks['not-found']} not found, {checks['unanswered']} unanswered, "
        f"{checks['pending']} pending. Look here before searching again: "
        f"`tadu finding list --dir {where}`, `tadu check list --dir {where}`."
    )
