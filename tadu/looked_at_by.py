"""Whether a model, or any model of a maker, has looked at a record."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.is_real_look import is_real_look
from tadu.model_maker import model_maker

if TYPE_CHECKING:
    from datetime import date

    from tadu.assessed_record import AssessedRecord


def looked_at_by(record: AssessedRecord, name: str, since: date | None) -> bool:
    """True for a real look at the present text by `<maker>/<model>` or `<maker>`, since a day."""
    return any(
        name in (view.data["model"], model_maker(view.data))
        and (since is None or str(view.data["assessed"]) >= since.isoformat())
        for view in record.views
        if view.current and is_real_look(view)
    )
