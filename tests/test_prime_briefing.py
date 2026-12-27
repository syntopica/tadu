from datetime import date
from pathlib import Path

from tadu.prime_briefing import prime_briefing
from tadu.scope import Scope


def test_empty_briefing_is_bounded_and_names_the_markdown_workflow(tmp_path: Path) -> None:
    scope = Scope((str(tmp_path),))
    text = prime_briefing((), None, date(2026, 11, 24), scope=scope, tasks=False)
    assert text.startswith("Open: 0 items.")
    assert "TODO.md" in text
    assert len(text) < 2000
