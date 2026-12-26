import pytest

from tadu.word_stem import word_stem


@pytest.mark.parametrize(
    "words",
    [
        ("update", "updates", "updated", "updating"),
        ("cache", "caches", "cached", "caching"),
        ("file", "files"),
        ("fix", "fixes", "fixed", "fixing"),
        ("class", "classes"),
        ("process", "processes", "processing"),
        ("battery", "batteries"),
    ],
)
def test_the_forms_of_one_word_share_a_stem(words: tuple[str, ...]) -> None:
    assert len({word_stem(word) for word in words}) == 1


def test_a_short_word_stays_whole() -> None:
    assert [word_stem(word) for word in ("does", "use", "red")] == ["doe", "use", "red"]
