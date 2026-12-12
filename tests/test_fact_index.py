from sample_fact_collection import sample_fact_collection

from tadu.fact_index import FactIndex


def test_fields() -> None:
    col = sample_fact_collection()
    index = FactIndex((col,), {"f-x": (col, {})}, {"f-x": ("f-y",)})
    assert index.collections == (col,)
    assert index.successors["f-x"] == ("f-y",)
