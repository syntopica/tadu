from tadu.provider_error import ProviderError


def test_an_error_is_an_answer_unless_said_otherwise() -> None:
    assert isinstance(ProviderError("x"), ValueError)
    assert not ProviderError("x").silent
    assert ProviderError("x", silent=True).silent
