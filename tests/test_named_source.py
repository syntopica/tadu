import pytest

from tadu.named_source import named_source


@pytest.mark.parametrize(
    ("content", "source"),
    [
        (b'{"source": "mail:a"}', "mail:a"),
        (b'{"source": "mail:a", "source": "mail:b"}', None),
        (b'{"source": 3}', None),
        (b'{"source": "nothing"}', None),
        (b'["mail:a"]', None),
        (b"\xff", None),
        (b"[" * 100_000, None),
    ],
)
def test_only_a_sure_source(content: bytes, source: str | None) -> None:
    assert named_source(content) == source
