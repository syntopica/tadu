import pytest

from tadu.remote_identity import remote_identity


@pytest.mark.parametrize(
    "other",
    [
        "git@host:a/b.git",
        "ssh://git@host/a/b",
        "ssh://host:22/a/b",
        "https://host:443/a/b.git/",
    ],
)
def test_the_same_remote_written_differently(other: str) -> None:
    assert remote_identity(other) == remote_identity("https://host/a/b")


@pytest.mark.parametrize(
    "other",
    [
        "ssh://host:2222/a/b",
        "https://host:22/a/b",
        "https://other/a/b",
        "https://host/a/c",
        "ssh://host:port/a/b",
    ],
)
def test_another_remote(other: str) -> None:
    assert remote_identity(other) != remote_identity("ssh://host/a/b")


def test_without_parts_the_text_is_compared() -> None:
    assert remote_identity("/srv/shop.git\n") == "/srv/shop.git"
    assert remote_identity("/srv/shop.git") != remote_identity("/srv/shop")
    assert remote_identity("https://[broken/a/b") == "https://[broken/a/b"
