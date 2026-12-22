"""The adopt command."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.adopt_source import adopt_source
from tadu.config_error import ConfigError
from tadu.history_error import HistoryError
from tadu.provider_error import ProviderError
from tadu.source_link_error import SourceLinkError
from tadu.task_command_error import TaskCommandError
from tadu.task_file_error import TaskFileError
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse
    from datetime import date

_REFUSALS = (
    ConfigError,
    HistoryError,
    ProviderError,
    SourceLinkError,
    TaskCommandError,
    TaskFileError,
    WorkspaceError,
)


def run_adopt(args: argparse.Namespace, today: date) -> int:
    """`adopt_source`, with a refusal printed; exit 0 or 2."""
    try:
        return adopt_source(args, today)
    except _REFUSALS as error:
        print(f"tadu adopt: {error}", file=sys.stderr)
        return 2
