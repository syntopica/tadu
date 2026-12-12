from dataclasses import replace
from pathlib import Path

from sample_fact_collection import sample_fact_collection

from tadu.build_fact_index import build_fact_index
from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_collection import FactCollection
from tadu.fact_file import FactFile
from tadu.fact_index import FactIndex
from tadu.read_fact_files import read_fact_files


def fact_context(
    tmp_path: Path, facts: list[dict[str, object]]
) -> tuple[FactCollection, tuple[FactFile, ...], FactIndex]:
    """Write the facts canonically by state, then read them back with their index."""
    for item in facts:
        folder = "open" if item["state"] == "claimed" else "closed"
        (tmp_path / folder).mkdir(exist_ok=True)
        (tmp_path / folder / f"{item['id']}.json").write_text(canonical_fact_text(item))
    collection = replace(sample_fact_collection(), directory=tmp_path)
    return collection, read_fact_files(collection), build_fact_index((collection,))
