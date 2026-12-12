from tadu.fact_source_fields import FACT_SOURCE_FIELDS
from tadu.fact_source_options import FACT_SOURCE_OPTIONS


def test_every_kind_takes_its_required_fields() -> None:
    assert list(FACT_SOURCE_OPTIONS) == list(FACT_SOURCE_FIELDS)
    for kind, required in FACT_SOURCE_FIELDS.items():
        assert set(required) - {"sha256"} <= set(FACT_SOURCE_OPTIONS[kind])
