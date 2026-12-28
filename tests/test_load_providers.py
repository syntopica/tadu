from pathlib import Path

import pytest
from absolute_program import absolute_program

from tadu.cli import main
from tadu.config_error import ConfigError
from tadu.load_providers import load_providers
from tadu.provider import Provider

MAILAPP, WORK = absolute_program("mailapp"), Path("/home/ana/work").absolute()


def test_a_provider_of_the_user(user_file: Path) -> None:
    user_file.write_text(
        f'version = 1\n[providers.mail]\ncommand = ["{MAILAPP}", "x"]\n'
        f'auto = ["{WORK.as_posix()}"]\n'
    )
    mail = Provider("mail", (MAILAPP, "x"), (WORK,))
    assert load_providers(no_config=False) == {"mail": mail}
    assert load_providers(no_config=True) == {}


@pytest.mark.parametrize(
    "body",
    [
        'command = ["mailapp"]',
        "command = []",
        'command = "x"',
        'command = ["/a"]\nauto = ["work"]',
        'command = ["/a"]\nextra = 1',
    ],
)
def test_a_provider_that_is_not_valid(user_file: Path, body: str) -> None:
    user_file.write_text(f"version = 1\n[providers.mail]\n{body}\n")
    with pytest.raises(ConfigError, match=r"providers\.mail"):
        load_providers(no_config=False)


@pytest.mark.parametrize(
    ("text", "match"),
    [("version = 1\nproviders = 1\n", "providers must be"), ("version = 2\n", "version")],
)
def test_a_file_that_cannot_be_used(user_file: Path, text: str, match: str) -> None:
    user_file.write_text(text)
    with pytest.raises(ConfigError, match=match):
        load_providers(no_config=False)


def test_no_file_and_no_table(user_file: Path) -> None:
    assert load_providers(no_config=False) == {}
    user_file.write_text("version = 1\n")
    assert load_providers(no_config=False) == {}


def test_only_the_default_file_names_providers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = tmp_path / "other.toml"
    other.write_text('version = 1\n[providers.mail]\ncommand = ["/bin/x"]\n')
    monkeypatch.setenv("TADU_CONFIG", str(other))
    assert load_providers(no_config=False) == {}
    assert main(["list", str(tmp_path)]) == 2  # rejected as an unknown key, as today


def test_other_commands_accept_a_config_with_providers(
    user_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = main(["list", str(tmp_path)])
    expected = capsys.readouterr()
    user_file.write_text('version = 1\n[providers.mail]\ncommand = ["/bin/x"]\n')
    assert main(["list", str(tmp_path)]) == before
    assert capsys.readouterr() == expected
