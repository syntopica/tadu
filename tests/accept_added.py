from pathlib import Path

from fact_add_argv import fact_add_argv

from tadu.cli import main


def accept_added(root: Path, *more: str) -> str:
    """Add a claimed fact through the CLI; its id. Later options override the defaults."""
    before = set((root / "facts/open").glob("f-*.json"))
    assert main([*fact_add_argv(root / "facts", *more), "--write"]) == 0
    return next(p for p in (root / "facts/open").glob("f-*.json") if p not in before).stem
