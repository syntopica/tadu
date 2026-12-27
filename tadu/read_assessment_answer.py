"""Read the form a model filled in."""

from __future__ import annotations

import sys
from pathlib import Path

from tadu.fact_write_error import FactWriteError
from tadu.parse_strict_json import parse_strict_json
from tadu.read_text_exact import read_text_exact

_FORM = (
    "of",
    "seen",
    "model",
    "verdict",
    "confidence",
    "did",
    "looked_at",
    "reason",
    "independent",
    "assessed",
)


def read_assessment_answer(file: str) -> dict[str, object]:
    """The answer in `file`, or in standard input for `-`.

    FactWriteError when it is not a JSON object or holds a key outside the form: an answer must
    not arrive with its own settlement.
    """
    try:
        # bytes, not sys.stdin's text: on Windows that is read in the system's code page
        text = sys.stdin.buffer.read().decode() if file == "-" else read_text_exact(Path(file))
        answer = parse_strict_json(text)
    except ValueError as error:  # ValueError includes StrictJsonError and bad UTF-8
        msg = f"answer: not the JSON form of tadu assessment brief: {error}"
        raise FactWriteError((msg,)) from error
    if not isinstance(answer, dict):
        msg = "answer: must be the JSON object of tadu assessment brief"
        raise FactWriteError((msg,))
    other = tuple(f"{key}: not a key of the form" for key in answer if key not in _FORM)
    if other:
        raise FactWriteError(other)
    return answer
