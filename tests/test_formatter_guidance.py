from pathlib import Path

import pytest


@pytest.mark.parametrize("name", ["rule_block_v6.md", "rule_block_v6_tasks.md"])
def test_rule_keeps_formatters_off_the_backlog(name: str) -> None:
    text = " ".join((Path(__file__).resolve().parents[1] / "tadu" / name).read_text().split())
    assert "Keep formatters and linters off the backlog" in text
    assert "`.prettierignore`" in text
    assert "needs `tadu doctor .` and no other check" in text
