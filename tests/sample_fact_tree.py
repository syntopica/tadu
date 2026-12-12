import json
from dataclasses import replace
from pathlib import Path

from sample_fact_collection import sample_fact_collection
from sample_verified_fact import sample_verified_fact

from tadu.fact_collection import FactCollection

A = "f-aaaaaaaa-0000-4000-8000-000000000001"
B = "f-aaaaaaaa-0000-4000-8000-000000000002"
C = "f-bbbbbbbb-0000-4000-8000-000000000003"
D = "f-cccccccc-0000-4000-8000-000000000004"


def fact(fact_id: str, **change: object) -> dict[str, object]:
    out = sample_verified_fact()
    out["id"] = fact_id
    out.update(change)
    return out


def tree(tmp_path: Path, facts: list[dict[str, object]]) -> FactCollection:
    """Write each fact to open/ or closed/ by state, named by its id."""
    for item in facts:
        folder = "open" if item["state"] in ("claimed", "verified") else "closed"
        (tmp_path / folder).mkdir(exist_ok=True)
        (tmp_path / folder / f"{item['id']}.json").write_text(json.dumps(item))
    return replace(sample_fact_collection(), directory=tmp_path)
