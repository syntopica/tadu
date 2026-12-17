"""Check the verdict of an assessment against its percentage."""

from __future__ import annotations

_EVEN = 50
_MOST = 100
_MEANING = "confidence is how likely the record is right, not how sure you are of your verdict"


def assessment_verdict_problems(record: dict[str, object]) -> tuple[str, ...]:
    """`unable` has no percentage; a low agreement or a high disagreement misread the question."""
    verdict, confidence = record.get("verdict"), record.get("confidence")
    if verdict == "unable":
        none = "confidence: a model that could not judge gives none"
        return (none,) if "confidence" in record else ()
    if type(confidence) is not int or not 0 <= confidence <= _MOST:
        return ("confidence: must be a whole number from 0 to 100",)
    if (verdict == "agree" and confidence < _EVEN) or (
        verdict == "disagree" and confidence > _EVEN
    ):
        return (f"confidence: {verdict} at {confidence} contradicts itself: {_MEANING}",)
    return ()
