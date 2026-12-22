"""Why `tadu adopt` cannot do what was asked, before it looks at any repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.adopt_params import ADOPT_PARAMS
from tadu.adopt_repository_refusal import adopt_repository_refusal
from tadu.split_source import split_source
from tadu.task_add_refusal import task_add_refusal

if TYPE_CHECKING:
    import argparse

    from tadu.local_config import LocalConfig
    from tadu.provider import Provider
    from tadu.workspace import Workspace


def adopt_refusal(
    args: argparse.Namespace,
    workspace: Workspace,
    local: LocalConfig,
    providers: dict[str, Provider],
) -> str | None:
    """The reason, or None. ProviderError when the source is not PROVIDER:ID."""
    name = split_source(args.source)[0]
    given = [param.flag for param in ADOPT_PARAMS if getattr(args, param.name) is not None]
    if args.task is not None and given:
        return f"--task names a task that exists, so it takes no {', '.join(given)}"
    if name not in providers:
        return f"no provider {name} in [providers] of your config.toml"
    return adopt_repository_refusal(args.repository, workspace, local) or task_add_refusal(args)
