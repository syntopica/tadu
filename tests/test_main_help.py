import pytest

from tadu.build_parser import build_parser
from tadu.cli import main
from tadu.command_groups import COMMAND_GROUPS
from tadu.main_help import main_help


def test_every_command_is_in_one_group() -> None:
    names = [name for commands in COMMAND_GROUPS.values() for name in commands]
    assert sorted(names) == sorted(build_parser(None)[1])


def test_the_help_fits_a_terminal() -> None:
    assert max(map(len, main_help().splitlines())) <= 80


@pytest.mark.parametrize("argv", [[], ["--help"], ["-h"]])
def test_tadu_alone_prints_the_help(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(argv)
    assert stopped.value.code == 0
    text = capsys.readouterr().out
    assert text.startswith("usage: tadu COMMAND [options]\n\nYour project's backlog")
    assert "tadu init --write" in text
    assert "--version" in text


def test_a_command_keeps_its_name_in_its_own_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["next", "--help"])
    text = " ".join(capsys.readouterr().out.split())
    assert text.startswith("usage: tadu next [-h]")
    assert "without a person, most pressing first" in text
