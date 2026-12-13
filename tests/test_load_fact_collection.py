import json
from pathlib import Path

import pytest

from tadu.fact_collection_error import FactCollectionError
from tadu.fact_predicate import FactPredicate
from tadu.load_fact_collection import load_fact_collection
from tadu.newer_format_error import NewerFormatError

EXAMPLE: dict[str, object] = {
    "tadu": 2,
    "record": "fact",
    "name": "Example matter",
    "topics": {"housing": "Housing", "debts": "Debts"},
    "predicates": {
        "letter-received": {"value": "date"},
        "outstanding-balance": {"value": "money", "stale_after_days": 30},
        "stage": {"value": "enum", "values": ["a", "b"]},
    },
    "evidence_roots": {"archive": "~/archive"},
    "scan": ["reports/**/*.md"],
    "scan_exclude": ["reports/old/**"],
}


def write(tmp_path: Path, manifest: object, text: str | None = None) -> Path:
    path = tmp_path / "facts" / "tadu-facts.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text if text is not None else json.dumps(manifest), encoding="utf-8")
    return path


def problems_of(tmp_path: Path, manifest: object, text: str | None = None) -> tuple[str, ...]:
    with pytest.raises(FactCollectionError) as caught:
        load_fact_collection(write(tmp_path, manifest, text))
    return caught.value.problems


def test_example_manifest_loads(tmp_path: Path) -> None:
    path = write(tmp_path, EXAMPLE)
    loaded = load_fact_collection(path)
    assert (loaded.directory, loaded.manifest, loaded.version) == (path.parent, path, 2)
    assert (loaded.name, loaded.claimed_stale_after_days) == ("Example matter", 14)
    assert loaded.topics == {"housing": "Housing", "debts": "Debts"}
    assert loaded.predicates["outstanding-balance"] == FactPredicate("money", (), 30)
    assert loaded.predicates["stage"] == FactPredicate("enum", ("a", "b"), None)
    assert loaded.evidence_roots == {"archive": Path("~/archive").expanduser()}
    assert (loaded.scan, loaded.scan_exclude) == (("reports/**/*.md",), ("reports/old/**",))


def test_minimal_manifest_defaults(tmp_path: Path) -> None:
    minimal = {"tadu": 2, "record": "fact", "topics": {}, "predicates": {}}
    loaded = load_fact_collection(write(tmp_path, minimal))
    assert (loaded.name, loaded.scan, loaded.evidence_roots) == ("facts", (), {})
    assert loaded.claimed_stale_after_days == 14


def test_x_keys_and_stale_days_override(tmp_path: Path) -> None:
    manifest = {**EXAMPLE, "x-owner": "ana", "claimed_stale_after_days": 3}
    assert load_fact_collection(write(tmp_path, manifest)).claimed_stale_after_days == 3


@pytest.mark.parametrize(
    ("change", "fragment"),
    [
        ({"tadu": None}, "tadu"),
        ({"tadu": "2"}, "tadu"),
        ({"tadu": 1}, "tadu"),
        ({"record": "task"}, "record"),
        ({"record": None}, "record"),
        ({"name": 3}, "name"),
        ({"topics": None}, "topics"),
        ({"predicates": None}, "predicates"),
        ({"predicates": {"p": {"value": "blob"}}}, "predicates.p.value"),
        ({"claimed_stale_after_days": 0}, "claimed_stale_after_days"),
        ({"evidence_roots": {"a": 1}}, "evidence_roots.a"),
        ({"scan": ["/abs"]}, "scan[0]"),
        ({"scan": ["nowhere:a/*.md"]}, "scan[0]: evidence root nowhere"),
        ({"scan_exclude": ["nowhere:a/*.md"]}, "scan_exclude[0]: evidence root nowhere"),
        ({"mystery": 1}, "mystery"),
    ],
)
def test_defects_name_the_key(tmp_path: Path, change: dict[str, object], fragment: str) -> None:
    problems = problems_of(tmp_path, {**EXAMPLE, **change})
    assert any(p.startswith(fragment) for p in problems)


@pytest.mark.parametrize("missing", ["tadu", "record", "topics", "predicates"])
def test_missing_required_keys(tmp_path: Path, missing: str) -> None:
    manifest = {k: v for k, v in EXAMPLE.items() if k != missing}
    assert f"{missing}: required" in problems_of(tmp_path, manifest)


@pytest.mark.parametrize("text", ["{", '{"tadu": 2, "tadu": 2}', "[]", "NaN"])
def test_unreadable_json(tmp_path: Path, text: str) -> None:
    assert problems_of(tmp_path, None, text)


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FactCollectionError) as caught:
        load_fact_collection(tmp_path / "tadu-facts.json")
    assert caught.value.problems[0].startswith("cannot read:")


def test_newer_format(tmp_path: Path) -> None:
    with pytest.raises(NewerFormatError):
        load_fact_collection(write(tmp_path, {**EXAMPLE, "tadu": 3}))
