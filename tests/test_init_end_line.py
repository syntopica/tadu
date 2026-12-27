from tadu.init_end_line import init_end_line


def test_the_next_command_works_as_printed() -> None:
    expected = "next: tadu add 'my repo' --title \"What to do first\" --write"
    assert init_end_line("my repo", write=True) == expected
    assert "nothing written" in init_end_line(".", write=False)
