"""Build a repository once per test process, for tests to copy."""

import functools
import os
import tempfile
from collections.abc import Callable
from pathlib import Path

import pytest
from config_home_variable import CONFIG_HOME
from home_variable import HOME

# Read at import, before any test can change PATH.
PATH = os.environ.get("PATH", os.defpath)
# Held until the process exits, which is when each folder is removed.
FOLDERS: list[tempfile.TemporaryDirectory[str]] = []


@functools.cache
def ready_template(build: Callable[[Path, *tuple[str, ...]], None], *args: str) -> Path:
    """The folder `build(folder, *args)` filled, free of the calling test's environment."""
    FOLDERS.append(tempfile.TemporaryDirectory(prefix="tadu-template-"))
    folder = Path(FOLDERS[-1].name)
    with pytest.MonkeyPatch.context() as patch:
        for name in [name for name in os.environ if name.startswith("GIT_")]:
            patch.delenv(name)
        patch.setenv("PATH", PATH)
        patch.setenv(HOME, str(folder))
        patch.setenv(CONFIG_HOME, str(folder))
        build(folder, *args)
    return folder
