"""The assessment: what one model thinks of one fact, finding or check."""

from __future__ import annotations

from tadu.record_kind import RecordKind

ASSESSMENT_KIND = RecordKind(
    name="assessment",
    folder="assessments",
    prefix="a-",
    keys=(
        "tadu",
        "id",
        "record",
        "of",
        "model",
        "verdict",
        "confidence",
        "did",
        "looked_at",
        "reason",
        "independent",
        "seen",
        "assessed",
        "created",
        "created_by",
        "settlement",
    ),
    required=(
        "tadu",
        "id",
        "record",
        "of",
        "model",
        "verdict",
        "reason",
        "independent",
        "seen",
        "assessed",
        "created",
        "created_by",
    ),
    lists=("did", "looked_at", "reason"),
    filled=("did", "reason"),
    lines=("created_by",),
    dates=("assessed", "created"),
    choices={"verdict": ("agree", "doubt", "disagree", "unable")},
    managed=("tadu", "id", "record", "created", "created_by", "settlement"),
)
