"""What a command about sources works on."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from tadu.fetched_workspace import fetched_workspace
from tadu.load_local_config import load_local_config
from tadu.load_providers import load_providers

if TYPE_CHECKING:
    import argparse

    from tadu.local_config import LocalConfig
    from tadu.provider import Provider
    from tadu.remote_tip import RemoteTip
    from tadu.workspace import Workspace


def source_scope(
    args: argparse.Namespace,
) -> tuple[Workspace, RemoteTip, LocalConfig, dict[str, Provider]]:
    """The workspace as its remote has it, this machine's paths and the user's providers.

    HistoryError, WorkspaceError or ConfigError when one of them cannot be loaded.
    """
    directory = Path(args.workspace)
    workspace, tip = fetched_workspace(directory)
    local = load_local_config(directory, workspace)
    providers = load_providers(no_config=getattr(args, "no_config", False))
    return workspace, tip, local, providers
