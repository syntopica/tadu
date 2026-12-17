"""The help of every `set` says how to write a list."""

import pytest

from tadu.cli import main


@pytest.mark.parametrize("kind", ["fact", "finding", "check"])
def test_the_help_of_set_says_how_to_write_a_list(
    kind: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit):
        main([kind, "set", "--help"])
    said = " ".join(capsys.readouterr().out.split())
    assert "one text or a JSON array" in said
    assert ("12.50 EUR" in said) == (kind == "fact")
