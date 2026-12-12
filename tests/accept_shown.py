from pathlib import Path

import pytest

from tadu.cli import main


def accept_shown(root: Path, capsys: pytest.CaptureFixture[str], fact_id: str) -> list[str]:
    """The lines `fact show` prints, so a superseded fact's status can be read."""
    capsys.readouterr()
    assert main(["fact", "show", fact_id, "--dir", str(root)]) == 0
    return capsys.readouterr().out.splitlines()
