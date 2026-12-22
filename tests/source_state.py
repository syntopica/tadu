"""What the fake provider has now."""

import json

from source_checkouts import SourceWorkspace


def source_state(work: SourceWorkspace, source_id: str = "a") -> str:
    state = json.loads((work.provider / "state.json").read_text())
    return str(state["items"][source_id]["state"])
