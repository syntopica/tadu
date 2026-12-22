import pytest

from tadu.source_mark_pattern import SOURCE_MARK_PATTERN


def test_a_random_uuid_urn() -> None:
    assert SOURCE_MARK_PATTERN.fullmatch("urn:uuid:11111111-1111-4111-8111-111111111111")


@pytest.mark.parametrize(
    "mark",
    [
        "11111111-1111-4111-8111-111111111111",
        "urn:uuid:11111111-1111-1111-8111-111111111111",
        "urn:uuid:11111111-1111-4111-8111-11111111111A",
        "urn:uuid:11111111-1111-4111-8111-111111111111\n",
    ],
)
def test_what_is_no_mark(mark: str) -> None:
    assert not SOURCE_MARK_PATTERN.fullmatch(mark)
