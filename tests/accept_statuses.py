import json
from pathlib import Path

import pytest

from tadu.cli import main


def accept_statuses(root: Path, capsys: pytest.CaptureFixture[str], *flags: str) -> dict[str, str]:
    """Id to computed status of `fact list --json`,."""
    capsys.readouterr()
    assert main(["fact", "list", "--json", "--dir", str(root), *flags]) == 0
    return {f["id"]: f["status"] for f in json.loads(capsys.readouterr().out)}
