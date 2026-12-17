"""The published finding and check schemas and the validator agree on structure."""

import json
from dataclasses import replace
from pathlib import Path

import jsonschema
import pytest
from sample_fact_collection import sample_fact_collection
from sample_records import C, F, sample_check, sample_finding

from tadu.record_kinds import RECORD_KINDS
from tadu.record_problems import record_problems

SPEC = Path(__file__).resolve().parent.parent / "spec"
SCHEMAS = {name: json.loads((SPEC / f"{name}.v1.schema.json").read_text()) for name in RECORD_KINDS}
COLLECTION = replace(sample_fact_collection(), persons={"tenant": "Ana", "landlord": "Ben"})
SAMPLES = {"finding": sample_finding(), "check": sample_check()}
BAD: tuple[object, ...] = (5, "", " ", [5], [""], ["a\nb"], "a\nb", {"a": 1}, None, True)


def agrees(record: dict[str, object], name: str) -> bool:
    valid = jsonschema.Draft202012Validator(SCHEMAS[name]).is_valid(record)
    return valid == (record_problems(record, RECORD_KINDS[name], COLLECTION)[0] == ())


@pytest.mark.parametrize("name", ["finding", "check"])
def test_the_schema_names_the_keys_the_code_writes(name: str) -> None:
    kind = RECORD_KINDS[name]
    assert tuple(SCHEMAS[name]["properties"]) == kind.keys == tuple(SAMPLES[name])
    assert tuple(SCHEMAS[name]["required"]) == kind.required
    assert record_problems(SAMPLES[name], kind, COLLECTION) == ((), ())
    jsonschema.validate(SAMPLES[name], SCHEMAS[name])


@pytest.mark.parametrize("name", ["finding", "check"])
def test_a_missing_or_bad_key_is_refused_by_both(name: str) -> None:
    sample = SAMPLES[name]
    kind = RECORD_KINDS[name]
    assert agrees(sample | {"x-note": 1, "unknown": 2}, name)
    for key in kind.keys:
        # a digest of an id that is no longer listed is only the validator's to see
        if key not in ("facts", "checks"):
            assert agrees({k: v for k, v in sample.items() if k != key}, name), key
        for bad in BAD:
            # what the manifest declares is not structure
            if key not in ("topic", "favours"):
                assert agrees(sample | {key: bad}, name), (key, bad)


@pytest.mark.parametrize("status", ["answered", "not-found", "unanswered", "pending"])
def test_only_a_pending_check_goes_without_result_and_date(status: str) -> None:
    check = sample_check() | {"status": status}
    for gone in (("result",), ("checked",), ("result", "checked")):
        bare = {k: v for k, v in check.items() if k not in gone}
        assert agrees(bare, "check")
        assert bool(record_problems(bare, RECORD_KINDS["check"], COLLECTION)[0]) == (
            status != "pending"
        )


def test_what_only_the_validator_sees() -> None:
    kind = RECORD_KINDS["finding"]
    finding = sample_finding()
    for change, text in (
        ({"facts": [F, F]}, "listed twice"),
        ({"facts": [], "checks": []}, "at least one fact or check"),
        ({"facts": []}, "one digest per listed"),
        ({"facts": [C]}, "list of f- ids"),
        ({"corrects": finding["id"]}, "cannot correct itself"),
    ):
        assert text in "; ".join(record_problems(finding | change, kind, COLLECTION)[0]), text
    undeclared = {"topic": "zed", "persons": ["zed"], "favours": "zed"}
    assert len(record_problems(finding | undeclared, kind, COLLECTION)[1]) == 3


def test_a_conclusion_and_a_method_cannot_be_empty() -> None:
    assert agrees(sample_finding() | {"statement": []}, "finding")
    assert agrees(sample_check() | {"how": []}, "check")
    empty = record_problems(sample_check() | {"how": []}, RECORD_KINDS["check"], COLLECTION)
    assert empty == (("how: must not be empty",), ())
