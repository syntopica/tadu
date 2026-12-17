"""Check one finding, check or assessment against its collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_problems import assessment_problems
from tadu.finding_rest_problems import finding_rest_problems
from tadu.record_declared_problems import record_declared_problems
from tadu.record_shape_problems import record_shape_problems

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_kind import RecordKind


def record_problems(
    record: dict[str, object], kind: RecordKind, collection: FactCollection
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The structural problems (V001), then the undeclared names (V005)."""
    shape = record_shape_problems(record, kind)
    if kind.name == "finding":
        shape += finding_rest_problems(record)
    elif kind.name == "assessment":
        shape += assessment_problems(record)
    elif record.get("status") != "pending":
        shape += tuple(
            f"{k}: required unless the check is pending"
            for k in ("result", "checked")
            if not record.get(k)
        )
    return shape, record_declared_problems(record, collection)
