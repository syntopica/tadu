"""Find the user's config file."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.config_settings import CONFIG_VARIABLE
from tadu.default_config_file import default_config_file

if TYPE_CHECKING:
    from collections.abc import Mapping


def user_config_file(explicit: str | None, environ: Mapping[str, str]) -> Path | None:
    """`--config FILE`, else $TADU_CONFIG, else config.toml in the user config directory.

    The first two must exist; the default place is read only when it holds the file.
    """
    named = explicit or environ.get(CONFIG_VARIABLE, "")
    if named:
        return Path(named).expanduser()
    return default_config_file()
