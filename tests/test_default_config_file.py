from pathlib import Path

from tadu.default_config_file import default_config_file


def test_only_when_it_is_there(user_file: Path) -> None:
    assert default_config_file() is None
    user_file.write_text("version = 1\n")
    assert default_config_file() == user_file
