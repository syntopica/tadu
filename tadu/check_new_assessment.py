"""Refuse an opinion of another text, or one whose maker may be misspelt."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.collection_assessments import collection_assessments
from tadu.fact_write_error import FactWriteError
from tadu.indexed_record import indexed_record
from tadu.model_maker import model_maker
from tadu.record_fingerprint import record_fingerprint

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.record_index import RecordIndex


def check_new_assessment(
    collection: FactCollection,
    index: RecordIndex,
    assessment: dict[str, object],
    allowed: tuple[str, ...],
) -> None:
    """FactWriteError unless the collection holds the record, unchanged, and knows the maker.

    `allowed` may hold `outdated` and `new-maker`, which lift the last two.
    """
    target, maker = str(assessment["of"]), model_maker(assessment)
    found = indexed_record(index, target)
    if found is None or not found[0].directory.samefile(collection.directory):
        msg = f"of: {collection.directory} holds no {target} that can be read"
        raise FactWriteError((msg,))
    if "outdated" not in allowed and assessment["seen"] != record_fingerprint(index, target):
        msg = (
            f"seen: {target} changed since that brief; judge it again from a new one, "
            "or keep this opinion of the earlier text with --outdated"
        )
        raise FactWriteError((msg,))
    opinions = collection_assessments(collection).values()
    known = sorted({model_maker(one) for items in opinions for one in items})
    if "new-maker" not in allowed and maker not in known:
        msg = (
            f"model: {maker} is new here (known: {', '.join(known) or 'none'}); "
            "add --new-maker if it is not another spelling of one of them"
        )
        raise FactWriteError((msg,))
