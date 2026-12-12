import json
import uuid
from pathlib import Path

from fact_add_argv import fact_add_argv

from tadu.cli import main

MANIFEST = {
    "tadu": 2,
    "record": "fact",
    "topics": {"housing": "Housing"},
    "predicates": {"letter-received": {"value": "date"}, "rent": {"value": "money"}},
}


def fact_dir(repo: Path) -> Path:
    """A new collection directory of the repository, with a manifest."""
    path = repo / f"c-{uuid.uuid4().hex[:8]}"
    path.mkdir()
    (path / "tadu-facts.json").write_text(json.dumps(MANIFEST))
    return path


def claimed_fact_file(directory: Path) -> Path:
    """Add one claimed fact to the collection and return its file."""
    main([*fact_add_argv(directory), "--write"])
    return next((directory / "open").glob("f-*.json"))
