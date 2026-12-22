"""The user's config file in its default place."""

from __future__ import annotations

from pathlib import Path

from platformdirs import user_config_dir

from tadu.config_settings import CONFIG_FILE_NAME


def default_config_file() -> Path | None:
    """config.toml in the user config directory, when it is there.

    platformdirs knows each system's directory: $XDG_CONFIG_HOME/tadu or ~/.config/tadu
    on Linux, ~/Library/Application Support/tadu on macOS, %LOCALAPPDATA%/tadu on Windows.
    """
    default = Path(user_config_dir("tadu", appauthor=False)) / CONFIG_FILE_NAME
    return default if default.is_file() else None
