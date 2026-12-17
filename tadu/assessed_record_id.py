"""The record that an assessment's id leads to."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.collection_assessments import collection_assessments
from tadu.named_record_id import named_record_id

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex


def assessed_record_id(index: RecordIndex, text: str) -> str:
    """The record judged by the assessment `text` names; any other text as it is."""
    if not text.startswith(ASSESSMENT_KIND.prefix):
        return text
    # keys: ids are UUID4, so two collections never share one
    judged = {
        str(opinion["id"]): record
        for collection in index.facts.collections
        for record, opinions in collection_assessments(collection).items()
        for opinion in opinions
    }
    return judged[named_record_id(judged, ASSESSMENT_KIND, text)]
