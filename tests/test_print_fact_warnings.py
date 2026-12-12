import pytest

from tadu.print_fact_warnings import print_fact_warnings


def test_one_line_each_on_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    print_fact_warnings(("a", "b"))
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "a\nb\n")
