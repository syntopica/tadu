"""Set up a provider program for a test."""

import json
import shutil
import sys
from collections.abc import Mapping
from pathlib import Path


def fake_provider(
    directory: Path,
    items: Mapping[str, object],
    *,
    answer: str | None = None,
    exit_code: int = 0,
) -> list[str]:
    """Write the script and its state into `directory`; return the provider's `command`."""
    script = directory / "provider.py"
    shutil.copy(Path(__file__).with_name("fake_provider_script.py"), script)
    state = {"items": items, "answer": answer, "exit_code": exit_code}
    (directory / "state.json").write_text(json.dumps(state))
    return [sys.executable, str(script)]
