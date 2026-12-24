"""The self-contained text a model needs to judge a record."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_brief_rules import ASSESSMENT_BRIEF_RULES
from tadu.assessment_form import assessment_form
from tadu.brief_evidence import brief_evidence
from tadu.brief_record import brief_record
from tadu.brief_related import brief_related
from tadu.finding_supports import finding_supports
from tadu.record_fingerprint import record_fingerprint
from tadu.record_kind_name import record_kind_name
from tadu.record_status import record_status

if TYPE_CHECKING:
    from datetime import date

    from tadu.record_index import RecordIndex


def assessment_brief(index: RecordIndex, record_id: str, today: date) -> str:
    """The rules, the record, what it rests on, the evidence, the names of related records, the form.

    It comes from `index` alone, as the fingerprint does, and never mentions an opinion.
    """
    finding = index.findings.get(record_id)
    under = finding_supports(finding[1], index, today) if finding else ()
    records = [brief_record(index, record_id, record_status(index, record_id, today))]
    records += [f"Under it: {brief_record(index, s.id, s.message)}" for s in under]
    evidence = brief_evidence(index, (record_id, *(s.id for s in under)))
    return "\n\n".join(
        (
            f"TADU ASSESSMENT BRIEF for {record_kind_name(record_id)} {record_id}",
            ASSESSMENT_BRIEF_RULES,
            "===== DATA BEGINS =====",
            *records,
            "\n".join(("Evidence, as this machine has it:", *(evidence or ("(no file named)",)))),
            brief_related(index, record_id, today),
            "===== DATA ENDS =====",
            "Fill in this form and give back only the JSON:",
            assessment_form(record_id, str(record_fingerprint(index, record_id))),
        )
    )
