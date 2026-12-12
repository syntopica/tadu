from tadu.fact_document_size_cap import MAX_DOCUMENT_BYTES


def test_the_cap_is_the_2_mb_of_the_spec() -> None:
    assert MAX_DOCUMENT_BYTES == 2_000_000
