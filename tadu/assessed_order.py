"""The order of the list of records that need another look."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_groups import ASSESSMENT_GROUPS
from tadu.is_real_look import is_real_look
from tadu.model_maker import model_maker
from tadu.record_kind_name import record_kind_name

if TYPE_CHECKING:
    from tadu.assessed_record import AssessedRecord

_KINDS = ("finding", "check", "fact")


def assessed_order(record: AssessedRecord) -> tuple[object, ...]:
    """Group; findings, checks, claimed facts, verified ones; fewest makers; oldest look; name."""
    looks = [v.data for v in record.views if v.current and is_real_look(v)]
    return (
        ASSESSMENT_GROUPS.index(str(record.group)),
        _KINDS.index(record_kind_name(record.id)),
        record.data.get("state") == "verified",
        len({model_maker(a) for a in looks}),
        max((str(a["assessed"]) for a in looks), default=""),
        str(record.data.get("topic")),
        str(record.data.get("subject")),
        record.id,
    )
