"""Every kind of record that a collection stores beside its facts."""

from __future__ import annotations

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.record_kinds import RECORD_KINDS

# Assessments stay out of RECORD_KINDS, which every index of findings and checks reads.
STORED_RECORD_KINDS = {**RECORD_KINDS, "assessment": ASSESSMENT_KIND}
