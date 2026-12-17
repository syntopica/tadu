"""The published fact schemas and tadu's validators agree on structure.

Keys, types, enums and the keys each state requires. Declared topics and predicates, value typing
by predicate, seals, history and evidence are not in the schema; their own tests cover them.
"""

import copy
import json
from pathlib import Path

import jsonschema
import pytest
from claimed_fact import claimed_fact
from sample_fact_collection import sample_fact_collection
from sample_verified_fact import sample_verified_fact

from tadu.fact_collection_error import FactCollectionError
from tadu.fact_key_order import FACT_KEY_ORDER
from tadu.fact_manifest_keys import FACT_MANIFEST_KEYS
from tadu.fact_problems import fact_problems
from tadu.fact_required_keys import FACT_REQUIRED_KEYS
from tadu.fact_source_fields import FACT_SOURCE_FIELDS
from tadu.fact_value_types import FACT_VALUE_TYPES
from tadu.load_fact_collection import load_fact_collection

SPEC = Path(__file__).resolve().parent.parent / "spec"
FACT = json.loads((SPEC / "fact.v1.schema.json").read_text())
MANIFEST = json.loads((SPEC / "fact-collection.v1.schema.json").read_text())
COLLECTION = sample_fact_collection()
OTHER = "f-bbbbbbbb-0000-4000-8000-000000000002"
# values both the schema and the validator refuse for any key of a fact or manifest
BAD: tuple[object, ...] = (5, "", [], {})


def samples() -> dict[str, dict[str, object]]:
    verified = sample_verified_fact()
    refuted = {k: v for k, v in verified.items() if k not in ("verified", "verified_by", "seal")}
    refuted |= {"state": "refuted", "closed": "2026-12-13", "resolution": "Shown false."}
    dropped = {k: v for k, v in refuted.items() if k != "sources"} | {"state": "dropped"}
    return {
        "verified": verified,
        "claimed": claimed_fact(str(verified["id"])),
        "refuted": refuted,
        "dropped": dropped,
    }


def fact_agrees(fact: dict[str, object]) -> bool:
    valid = jsonschema.Draft202012Validator(FACT).is_valid(fact)
    return valid == (fact_problems(fact, COLLECTION) == ())


def source_of(kind: str) -> dict[str, object]:
    fields = {"channel": "mail", "ecli": "ECLI:XX:1", "page": 1, "sha256": "a" * 64}
    dates = ("version_date", "date", "retrieved")
    return {"kind": kind} | {
        f: fields.get(f, "2026-03-14" if f in dates else "text") for f in FACT_SOURCE_FIELDS[kind]
    }


def test_the_schema_names_the_keys_the_code_writes() -> None:
    assert tuple(FACT["properties"]) == FACT_KEY_ORDER
    assert tuple(FACT["required"]) == FACT_REQUIRED_KEYS
    assert tuple(MANIFEST["properties"]) == FACT_MANIFEST_KEYS
    predicate = MANIFEST["properties"]["predicates"]["additionalProperties"]
    assert tuple(predicate["properties"]["value"]["enum"]) == FACT_VALUE_TYPES
    kinds = FACT["$defs"]["source"]["properties"]["kind"]["enum"]
    assert tuple(kinds) == tuple(FACT_SOURCE_FIELDS)


@pytest.mark.parametrize("state", ["verified", "claimed", "refuted", "dropped"])
def test_each_state_sample_is_valid_for_both(state: str) -> None:
    fact = samples()[state]
    assert fact_problems(fact, COLLECTION) == ()
    jsonschema.validate(fact, FACT)


@pytest.mark.parametrize("state", ["verified", "claimed", "refuted", "dropped"])
def test_dropping_or_breaking_any_key_agrees(state: str) -> None:
    base = samples()[state]
    extra = {"seal": "x", "closed": "2026-12-13", "resolution": "r", "verified": "2026-12-13"}
    for key in (*FACT_KEY_ORDER, *extra, "x-anything", "unknown"):
        changes = [None, *BAD] if key not in ("value", "topic", "predicate") else [None, 5, []]
        for change in changes:
            fact = copy.deepcopy(base)
            fact.pop(key, None) if change is None else fact.__setitem__(key, change)
            assert fact_agrees(fact), (state, key, change)
    assert fact_agrees(base | {"x-anything": {"kept": [1]}, "unknown": 1})


def test_the_states_and_their_extra_keys_agree() -> None:
    claimed = samples()["claimed"]
    for key in ("verified", "verified_by", "seal", "closed", "resolution"):
        assert fact_agrees(claimed | {key: "2026-12-13"}), key
    for state in ("claimed", "verified", "refuted", "dropped", "open", "Verified"):
        assert fact_agrees(samples()["verified"] | {"state": state}), state
    for by in ("agent:claude", "Agent:x", "owner", " ", "ana"):
        assert fact_agrees(samples()["verified"] | {"verified_by": by}), by
    for seal in ("sha256:" + "0" * 64, "sha256:abc", "md5:" + "0" * 32):
        assert fact_agrees(samples()["verified"] | {"seal": seal}), seal


def test_a_null_value_needs_supersedes_and_sources() -> None:
    verified = samples()["verified"]
    assert fact_agrees(verified | {"value": None})
    assert fact_agrees(verified | {"value": None, "supersedes": OTHER})
    claimed = samples()["claimed"]
    assert fact_agrees(claimed | {"value": None, "supersedes": OTHER})
    assert fact_agrees(claimed | {"value": None})


@pytest.mark.parametrize("kind", list(FACT_SOURCE_FIELDS))
def test_every_source_kind_agrees(kind: str) -> None:
    claimed = samples()["claimed"]
    source = source_of(kind)
    assert fact_agrees(claimed | {"sources": [source]})
    for field in FACT_SOURCE_FIELDS[kind]:
        broken = {k: v for k, v in source.items() if k != field}
        assert fact_agrees(claimed | {"sources": [broken]}), field
        assert fact_agrees(claimed | {"sources": [source | {field: ""}]}), field
    for field in ("version_date", "date", "retrieved"):
        assert fact_agrees(claimed | {"sources": [source | {field: "2026-2-30"}]}), field
    assert fact_agrees(
        claimed | {"sources": [source | {"checks": {"hash": "ok", "quote": "found"}}]}
    )


def test_ruling_checks_message_channel_and_verified_document_checks_agree() -> None:
    claimed, verified = samples()["claimed"], samples()["verified"]
    ruling = {"kind": "ruling", "court": "c", "date": "2026-03-14", "number": "1"}
    ok = {"hash": "ok", "quote": "found"}
    for source in (
        ruling,
        {k: v for k, v in ruling.items() if k != "number"},
        ruling | {"checks": ok},
        ruling | {"path": "p", "sha256": "a" * 64, "checks": ok},
        ruling | {"ecli": "E"},
        source_of("message") | {"channel": "phone"},
        source_of("document") | {"checks": {"hash": "bad", "quote": "found"}},
        source_of("document") | {"checks": {"hash": "ok", "quote": "maybe"}},
        source_of("document") | {"checks": {"hash": "ok", "quote": "unchecked", "reason": 1}},
        source_of("document") | {"checks": {"hash": "ok", "quote": "found", "extra": 1}},
        source_of("url") | {"checks": ok},
    ):
        assert fact_agrees(claimed | {"sources": [source]}), source
    unchecked = source_of("document")
    assert fact_agrees(verified | {"sources": [unchecked]})
    assert fact_agrees(verified | {"sources": [source_of("url")]})
    assert fact_agrees(verified | {"sources": ["text"]})


def manifest_agrees(manifest: dict[str, object], tmp_path: Path) -> bool:
    valid = jsonschema.Draft202012Validator(MANIFEST).is_valid(manifest)
    path = tmp_path / "tadu-facts.json"
    path.write_text(json.dumps(manifest))
    try:
        load_fact_collection(path)
    except FactCollectionError:
        return not valid
    return valid


def test_the_manifest_agrees_with_the_loader(tmp_path: Path) -> None:
    base: dict[str, object] = {
        "tadu": 2,
        "record": "fact",
        "name": "n",
        "topics": {"housing": "Housing"},
        "predicates": {
            "a": {"value": "date"},
            "b": {"value": "money", "stale_after_days": 30},
            "c": {"value": "enum", "values": ["x", "y"]},
        },
        "claimed_stale_after_days": 14,
        "evidence_roots": {"archive": "~/archive"},
        "scan": ["reports/**/*.md"],
        "scan_exclude": ["reports/old/**"],
        "persons": {"tenant": "Ana Example"},
        "person_rules": [],
        "x-team": {"kept": True},
    }
    assert manifest_agrees(base, tmp_path)
    for key in (*FACT_MANIFEST_KEYS, "unknown"):
        assert manifest_agrees({k: v for k, v in base.items() if k != key}, tmp_path), key
        for bad in (*BAD, None, True):
            if key == "tadu":
                continue
            assert manifest_agrees(base | {key: bad}, tmp_path), (key, bad)
    for tadu in (1, "2", None):
        assert manifest_agrees(base | {"tadu": tadu}, tmp_path), tadu
    predicate_sets: tuple[dict[str, object], ...] = (
        {"a": {"value": "float"}},
        {"a": {"value": "enum"}},
        {"a": {"value": "enum", "values": []}},
        {"a": {"value": "date", "stale_after_days": 0}},
        {"a": {"value": "date", "stale_after_days": True}},
        {"a": {"value": "date", "other": 1}},
        {"a": {"value": "date", "x-note": 1}},
        {"a": {}},
        {"a": 5},
    )
    for predicates in predicate_sets:
        assert manifest_agrees(base | {"predicates": predicates}, tmp_path), predicates
    for glob in (["../x"], ["a/../x"], ["a/.."], ["..x"], ["/abs"], ["~/x"], ["ok"], [""], [5]):
        assert manifest_agrees(base | {"scan": glob}, tmp_path), glob
    assert manifest_agrees(base | {"claimed_stale_after_days": 0}, tmp_path)


def test_the_person_keys_agree_with_the_loader(tmp_path: Path) -> None:
    base: dict[str, object] = {"tadu": 2, "record": "fact", "topics": {}, "predicates": {}}
    base |= {"persons": {"tenant": "Ana Example"}}
    for rule in ({"match": "a", "persons": ["tenant"]}, {"match": "a", "persons": []}, {}, 5):
        assert manifest_agrees(base | {"person_rules": [rule]}, tmp_path), rule
    for persons in ({"neutral": "x"}, {"No Slug": "x"}, {"a": 5}, {}):
        assert manifest_agrees(base | {"persons": persons}, tmp_path), persons
