"""The published assessment schema and the validator agree on structure."""

import json
from pathlib import Path

import jsonschema
import pytest
from sample_fact_collection import sample_fact_collection
from sample_records import C, sample_assessment

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.record_problems import record_problems

SPEC = Path(__file__).resolve().parent.parent / "spec"
SCHEMA = json.loads((SPEC / "assessment.v1.schema.json").read_text())
VALIDATOR = jsonschema.Draft202012Validator(SCHEMA)
BAD: tuple[object, ...] = (
    *(5, -1, 101, "", " ", [5], [""], ["a\nb"], "a\nb", {"a": 1}, None, True, []),
    *(
        ["text"],
        ["text", "opened"],
        ["opened", "opened"],
        ["supports"],
        ["guess"],
        "agree",
        "unable",
    ),
    *([{}], [{"as": "stands", "reason": " ", "by": "a", "on": "2026-05-02"}], [5]),
)


def valid(record: dict[str, object]) -> bool:
    """What both say; fails when they differ."""
    problems = record_problems(record, ASSESSMENT_KIND, sample_fact_collection())[0]
    assert VALIDATOR.is_valid(record) == (problems == ()), (record, problems)
    return not problems


def test_the_schema_names_the_keys_the_code_writes() -> None:
    assert tuple(SCHEMA["properties"]) == ASSESSMENT_KIND.keys == tuple(sample_assessment())
    assert tuple(SCHEMA["required"]) == ASSESSMENT_KIND.required
    jsonschema.validate(sample_assessment(), SCHEMA)
    assert valid(sample_assessment() | {"x-note": 1, "unknown": 2})


@pytest.mark.parametrize("verdict", ["agree", "doubt", "disagree", "unable"])
def test_a_missing_or_bad_key_is_refused_by_both(verdict: str) -> None:
    sample = sample_assessment() | {"verdict": verdict, "confidence": 50}
    if verdict == "unable":
        del sample["confidence"]
    assert valid(sample)
    for key in ASSESSMENT_KIND.keys:
        valid({k: v for k, v in sample.items() if k != key})
        for bad in BAD:
            valid(sample | {key: bad})


def test_what_goes_with_what() -> None:
    sample = sample_assessment()
    bare = {k: v for k, v in sample.items() if k not in ("confidence", "did", "looked_at")}
    assert valid(bare | {"verdict": "unable"})
    assert not valid(bare)
    assert valid({k: v for k, v in sample.items() if k != "looked_at"} | {"did": ["text"]})
    assert not valid(sample | {"did": ["opened", "supports"], "of": C})
    assert valid(sample | {"did": ["opened", "supports"]})
    assert not valid(sample | {"confidence": 51})
    assert not valid(sample | {"verdict": "agree", "confidence": 49})
