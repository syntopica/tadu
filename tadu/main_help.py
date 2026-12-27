"""The text of `tadu --help`."""

from __future__ import annotations

from tadu.command_groups import COMMAND_GROUPS

INTRO = """\
Your project's backlog as files in git, for people and coding agents.

Start here:
  tadu init --write                         start a backlog in this repository
  tadu add --title "Fix the login" --write  add a task
  tadu list                                 see what is open

A command that writes only shows what it would do until you add --write."""


def main_help() -> str:
    """What tadu is for, the first commands to run, and every command in its group."""
    groups = [
        "\n".join([f"{title}:", *(f"  {name:<12}{does}" for name, does in commands.items())])
        for title, commands in COMMAND_GROUPS.items()
    ]
    end = "`tadu COMMAND --help` lists the options of a command."
    return "\n\n".join([INTRO, *groups, end])
