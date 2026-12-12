from tadu.fact_source_fields import FACT_SOURCE_FIELDS


def test_document_fields() -> None:
    assert FACT_SOURCE_FIELDS["document"] == ("path", "sha256", "quote")
