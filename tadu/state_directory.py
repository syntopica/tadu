"""Where tadu keeps what belongs to this machine alone."""

from __future__ import annotations

import os
from pathlib import Path

from platformdirs import user_state_dir


def state_directory() -> Path:
    """$TADU_STATE_DIR, else the user's state directory for tadu."""
    explicit = os.environ.get("TADU_STATE_DIR")
    return Path(explicit or user_state_dir("tadu", appauthor=False))
