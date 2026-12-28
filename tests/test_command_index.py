"""The command reference opens with an index: each command's section, by the link a reader follows."""

import re
from pathlib import Path

from tadu.command_groups import COMMAND_GROUPS

TEXT = (Path(__file__).resolve().parent.parent / "docs" / "commands.md").read_text(encoding="utf-8")
INDEX, _, SECTIONS = TEXT.partition("\n## ")
COMMANDS = {name for group in COMMAND_GROUPS.values() for name in group}


def test_the_index_has_every_command() -> None:
    assert {name.split()[0] for name in re.findall(r"`([a-z ]+)`", INDEX)} >= COMMANDS


def test_the_index_links_every_section() -> None:
    headings = re.findall(r"^## (.+)$", f"## {SECTIONS}", re.MULTILINE)
    slugs = [re.sub(r"[^a-z -]", "", heading.lower()).replace(" ", "-") for heading in headings]
    assert sorted(re.findall(r"\(#([a-z-]+)\)", INDEX)) == sorted(slugs)


def test_the_index_fits_one_screen() -> None:
    assert len(INDEX.splitlines()) <= 30
