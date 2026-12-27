"""The backlog of this repository is public, so no task names a private place or address."""

import re
from pathlib import Path

import pytest

BACKLOG = Path(__file__).resolve().parents[1] / ".tadu"
PRIVATE = re.compile(
    r"(?!git@)\b[\w.+-]+@(?!example\.)(?:[\w-]+\.)+[a-z]{2,}\b"  # an email address
    r"|/Users/\w|/home/\w|~/(?!\.|work/)\w"  # a path on somebody's machine
    r"|\bop://|1password",  # where a secret is kept
    re.IGNORECASE,
)


@pytest.mark.parametrize(
    "text",
    [
        "write to someone@corp.test",
        "seen in ~/code/shop",
        "seen in /Users/someone/shop",
        "seen in /home/someone/shop",
        "op://Team/Item/password",
        "the 1Password item",
    ],
)
def test_private_data_is_found(text: str) -> None:
    assert PRIVATE.search(text)


@pytest.mark.parametrize(
    "text",
    [
        "git@github.com:acme/shop.git",
        "someone@example.com",
        "~/.config/tadu and ~/work/acme",
        "actions/checkout@v7.0.1",
    ],
)
def test_public_text_is_accepted(text: str) -> None:
    assert not PRIVATE.search(text)


def test_no_task_holds_private_data() -> None:
    lines = [
        f"{path.relative_to(BACKLOG)}:{number}"
        for path in sorted(BACKLOG.rglob("*.json"))
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if PRIVATE.search(line)
    ]
    assert lines == [], "correct these lines with `tadu set`; the backlog is public"
