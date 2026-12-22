from tadu.source_link_error import SourceLinkError


def test_it_is_a_value_error_with_its_message() -> None:
    error = SourceLinkError("two links")
    assert isinstance(error, ValueError)
    assert str(error) == "two links"
