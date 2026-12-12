from datetime import date
from pathlib import Path

from board_states import board_state
from golden_clock import golden_clock
from golden_json import golden_json
from golden_masked import masked

from tadu.board_payload import board_payload
from tadu.workspace_id import workspace_id


def golden_board_text(workspace: Path) -> str:
    """The board payload of the workspace at the golden clock, masked as the golden files are."""
    with golden_clock():
        payload = board_payload(board_state(workspace, "write"), 14, date(2026, 11, 15))
    return masked(golden_json(payload), workspace).replace(workspace_id(workspace), "<id>")
