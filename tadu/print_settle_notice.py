"""Say on stderr what an unattended settle left for a person."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.config_error import ConfigError
from tadu.load_providers import load_providers
from tadu.read_settle_status import read_settle_status
from tadu.settle_notice import settle_notice
from tadu.shown_text import shown_text

if TYPE_CHECKING:
    import argparse


def print_settle_notice(args: argparse.Namespace) -> None:
    """One line at most, and only with a workspace and a configured provider."""
    if args.workspace is None:
        return
    try:
        providers = load_providers(no_config=getattr(args, "no_config", False))
        said = None
        if providers:
            status = read_settle_status(Path(args.workspace))
            said = settle_notice(status, datetime.now(UTC))
    except (ConfigError, OSError) as error:
        said = shown_text(str(error), 1000)
    if said:
        print(f"tadu inbox: {said}", file=sys.stderr)
