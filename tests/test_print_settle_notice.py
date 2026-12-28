import argparse
from pathlib import Path

import pytest
from absolute_program import absolute_program

from tadu.print_settle_notice import print_settle_notice

NEVER = "tadu inbox: settle has never run on this machine\n"
PROVIDER = f'version = 1\n[providers.mail]\ncommand = ["{absolute_program("false")}"]\n'


def test_only_with_a_workspace_and_a_provider(
    tmp_path: Path, user_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = argparse.Namespace(workspace=str(tmp_path))
    print_settle_notice(args)
    user_file.write_text("version = 1\n")
    print_settle_notice(args)
    user_file.write_text(PROVIDER)
    print_settle_notice(argparse.Namespace(workspace=None))
    print_settle_notice(argparse.Namespace(workspace=str(tmp_path), no_config=True))
    assert capsys.readouterr() == ("", "")
    print_settle_notice(args)
    assert capsys.readouterr() == ("", NEVER)


def test_providers_that_are_not_valid_are_one_line(
    tmp_path: Path, user_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    user_file.write_text("version = 1\nproviders = 3\n")
    print_settle_notice(argparse.Namespace(workspace=str(tmp_path)))
    out, err = capsys.readouterr()
    assert (out, err.count("\n")) == ("", 1)
    assert err.startswith("tadu inbox: ")
    assert "providers must be tables" in err
