import json
from pathlib import Path

import pytest

from tadu.cli import main


def accept_codes(root: Path, capsys: pytest.CaptureFixture[str]) -> list[str]:
    """The sorted `doctor --json` codes of the repository, with the path's file name appended."""
    capsys.readouterr()
    main(["doctor", "--json", str(root)])
    found = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    return sorted(f"{f['code']}:{f['path'].rsplit('/', 1)[-1]}" for f in found)
