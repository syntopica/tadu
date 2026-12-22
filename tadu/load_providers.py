"""Load the providers of the user."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.config_error import ConfigError
from tadu.default_config_file import default_config_file
from tadu.parse_provider import parse_provider
from tadu.read_toml import read_toml
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    from tadu.provider import Provider


def load_providers(*, no_config: bool) -> dict[str, Provider]:
    """`[providers]` of the default config file, never of another one, by name."""
    path = None if no_config else default_config_file()
    if path is None:
        return {}
    try:
        tables = read_toml(path).get("providers", {})
    except WorkspaceError as error:
        raise ConfigError(str(error)) from error
    if not isinstance(tables, dict):
        msg = f"{path}: providers must be tables, [providers.NAME]"
        raise ConfigError(msg)
    # keys: the names of TOML tables are unique
    return {name: parse_provider(name, value, path) for name, value in tables.items()}
