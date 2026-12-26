import pytest

from tadu.title_words import title_words


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("Fixes the login_form", ("fix", "login", "form")),
        ("Añadir INFORMACIÓN", ("anadir", "informacion")),
        ("informacio\u0301n", ("informacion",)),
        ("STRASSE straße", ("strass", "strass")),
        ("Починить форму входа", ("починить", "форму", "входа")),
        ("x 7 -- _", ()),
    ],
    ids=["english", "accents", "accents apart", "folded case", "cyrillic", "nothing"],
)
def test_the_words_of_any_script(text: str, words: tuple[str, ...]) -> None:
    assert title_words(text) == words
