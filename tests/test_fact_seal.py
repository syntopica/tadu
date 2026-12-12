import json
from pathlib import Path
from typing import cast

import pytest

from tadu.fact_normal_form import fact_normal_form
from tadu.fact_seal import fact_seal

VECTORS = json.loads(
    (Path(__file__).parent.parent / "spec" / "fact-seal-vectors.json").read_text(encoding="utf-8")
)


@pytest.mark.parametrize("vector", VECTORS)
def test_vectors(vector: dict[str, object]) -> None:
    fact = cast("dict[str, object]", vector["input"])
    assert fact_normal_form(fact) == cast("str", vector["normal_form"]).encode()
    assert fact_seal(fact) == vector["seal"]


def test_seal_ignores_seal_and_key_order_but_not_content() -> None:
    fact = cast("dict[str, object]", VECTORS[0]["input"])
    bare = {key: value for key, value in fact.items() if key != "seal"}
    assert fact_seal(bare) == fact_seal(fact)
    assert fact_seal(dict(reversed(list(bare.items())))) == fact_seal(fact)
    assert fact_seal({**bare, "statement": ["The signal arrivee."]}) != fact_seal(fact)
