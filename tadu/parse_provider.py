"""Check one `[providers.NAME]` table."""

from __future__ import annotations

from pathlib import Path

from tadu.config_error import ConfigError
from tadu.provider import Provider
from tadu.provider_name_pattern import PROVIDER_NAME_PATTERN


def parse_provider(name: str, value: object, path: Path) -> Provider:
    """ConfigError for a name, key, command or workspace that cannot be used."""
    where = f"{path}: providers.{name}"
    if not PROVIDER_NAME_PATTERN.fullmatch(name):
        msg = f"{where}: a name is a lower-case letter, then letters, digits or -"
        raise ConfigError(msg)
    if not isinstance(value, dict) or set(value) - {"command", "auto"}:
        msg = f"{where} must be a table with command and, optionally, auto"
        raise ConfigError(msg)
    command, auto = value.get("command"), value.get("auto", [])
    if (
        not isinstance(command, list)
        or not all(isinstance(part, str) for part in command)
        or not command
        or not Path(command[0]).is_absolute()
    ):
        msg = f"{where}: command must be a list of strings, the first an absolute path"
        raise ConfigError(msg)
    if not isinstance(auto, list) or not all(
        isinstance(folder, str) and Path(folder).is_absolute() for folder in auto
    ):
        msg = f"{where}: auto must be a list of absolute paths"
        raise ConfigError(msg)
    return Provider(name, tuple(command), tuple(Path(folder) for folder in auto))
