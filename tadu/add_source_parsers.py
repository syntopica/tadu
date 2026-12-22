"""Declare the commands about sources: what a task was made from."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.adopt_params import ADOPT_PARAMS
from tadu.param_arguments import param_arguments

if TYPE_CHECKING:
    import argparse

    from tadu.intermixed_parser import IntermixedParser


def add_source_parsers(commands: argparse._SubParsersAction[IntermixedParser]) -> None:
    """Add `adopt`, `release` and `settle`. Each takes `--workspace DIR`, `--write` and `--json`."""
    adopt = commands.add_parser("adopt", help="link a source, such as a mail, to a task")
    adopt.add_argument(
        "source", metavar="SOURCE", help="PROVIDER:ID, the provider from [providers]"
    )
    adopt.add_argument(
        "--repository", required=True, metavar="KEY", help="the workspace repository of the task"
    )
    task = adopt.add_mutually_exclusive_group(required=True)
    task.add_argument("--title", help="add a task with this title")
    task.add_argument("--task", metavar="ID", help="link an open task, by id or unique prefix")
    for param in ADOPT_PARAMS:
        names, options = param_arguments(param)
        adopt.add_argument(*names, **options)  # type: ignore[arg-type]
    adopt.set_defaults(no_id=False)
    release = commands.add_parser("release", help="stop following a source and leave it as it is")
    release.add_argument("source", metavar="SOURCE", help="PROVIDER:ID, as it was adopted")
    settle = commands.add_parser("settle", help="complete the sources whose tasks are done")
    for command in (adopt, release, settle):
        command.add_argument(
            "--workspace", required=True, metavar="DIR", help="the workspace directory"
        )
        command.add_argument("--write", action="store_true", help="write; without it a dry run")
        command.add_argument("--json", action="store_true", help="print the result as JSON")
