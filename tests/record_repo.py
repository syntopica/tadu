"""An invented checkout for findings, checks and persons, and the ids of its records."""

import json
from pathlib import Path

from sample_fact_repo import MANIFEST, sample_fact_repo

from tadu.cli import main

PERSONS = {"tenant": "Ana Example", "landlord": "Ben Example", "law": "Statutes, no person"}
RULES = [
    {"match": "^tax/", "persons": ["law"]},
    {"match": "^housing/", "persons": ["tenant", "landlord"]},
]


def record_repo(root: Path) -> Path:
    """`sample_fact_repo` without its broken collection, with persons and their rules."""
    sample_fact_repo(root)
    (root / "other" / "tadu-facts.json").unlink()
    manifest = MANIFEST | {"persons": PERSONS, "person_rules": RULES}
    (root / "facts" / "tadu-facts.json").write_text(json.dumps(manifest))
    return root


def run(repo: Path, *argv: str) -> int:
    """`tadu` on the collection of `repo`."""
    return main([*argv, "--dir", str(repo / "facts")])


def records(repo: Path, folder: str) -> dict[str, Path]:
    """The records of `findings` or `checks` by subject."""
    files = (repo / "facts" / folder).glob("*.json")
    return {json.loads(f.read_text())["subject"]: f for f in files}


def add_finding(repo: Path, subject: str, *more: str) -> str:
    """Write a finding; its id."""
    base = ("finding", "add", "--topic", "housing", "--subject", subject, "--strength", "firm")
    rest = ("--statement", "The deposit is due.", "--by", "agent:a", "--write")
    assert run(repo, *base, *rest, *more) == 0
    return records(repo, "findings")[subject].stem


def add_check(repo: Path, subject: str, *more: str) -> str:
    """Write a check that found nothing; its id."""
    base = ("check", "add", "--topic", "housing", "--subject", subject, "--status", "not-found")
    rest = ("--question", "Any objection?", "--how", "Search the mailbox", "--result", "None.")
    assert run(repo, *base, *rest, "--by", "agent:a", "--write", *more) == 0
    return records(repo, "checks")[subject].stem
