from pathlib import Path

import pytest

from tadu.mcp_instructions import MCP_INSTRUCTIONS
from tadu.prime_workflow import prime_workflow

ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize(
    "text",
    [
        MCP_INSTRUCTIONS,
        "\n".join(prime_workflow(tasks=True)),
        (ROOT / "docs" / "agents.md").read_text(encoding="utf-8"),
    ],
)
def test_a_decision_holds_up_a_task_through_blocked_by(text: str) -> None:
    assert "blocked_by+=<decision id>" in text
