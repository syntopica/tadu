from tadu.canonical_fact_text import canonical_fact_text
from tadu.parse_strict_json import parse_strict_json

FACT: dict[str, object] = {
    "x-b": "1",
    "zzz": "2",
    "title": "Señal",
    "id": "f-1",
    "value": None,
    "notes": [],
    "links": ["u"],
    "closed": "",
    "x-a": "3",
    "aaa": "4",
}


def test_none_value_is_kept_and_empty_values_dropped() -> None:
    text = canonical_fact_text(FACT)
    assert '"value": null' in text
    assert "notes" not in text
    assert "closed" not in text
    assert text.endswith("}\n")
    assert "Señal" in text


def test_key_order() -> None:
    parsed = parse_strict_json(canonical_fact_text(FACT))
    assert isinstance(parsed, dict)
    assert list(parsed) == ["id", "title", "value", "links", "aaa", "zzz", "x-a", "x-b"]


def test_round_trip() -> None:
    text = canonical_fact_text(FACT)
    again = parse_strict_json(text)
    assert isinstance(again, dict)
    assert canonical_fact_text(again) == text
