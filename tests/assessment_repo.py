"""An invented checkout with opinions about its records, driven through the command line."""

import contextlib
import io
import json
from datetime import date
from pathlib import Path

from tadu.cli import main

ONE, TWO, SAME = "example-labs/reader-5", "other-labs/solver-3", "example-labs/reader-6"


def said(repo: Path, *argv: str) -> tuple[int, str, str]:
    """`tadu` on the collection of `repo`: exit status, standard output and standard error."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            status = main([*argv, "--dir", str(repo / "facts")])
        except SystemExit as stopped:
            status = int(str(stopped.code))
    return status, out.getvalue(), err.getvalue()


def form(repo: Path, record_id: str) -> dict[str, object]:
    """The form at the end of the record's brief."""
    status, out, _ = said(repo, "assessment", "brief", record_id)
    assert status == 0
    answer: dict[str, object] = json.loads(out[out.rindex("\n{\n") :])
    return answer


def filled(repo: Path, record_id: str, **over: object) -> dict[str, object]:
    """The form of a model that opened the evidence and agreed, with `over` in place."""
    answer = form(repo, record_id) | {
        "model": ONE,
        "verdict": "agree",
        "confidence": 95,
        "did": ["opened"],
        "looked_at": ["the letter, page 1"],
        "reason": ["It says so."],
        "independent": True,
    }
    return {k: v for k, v in (answer | over).items() if v != "gone"}


def add(repo: Path, answer: dict[str, object], *more: str) -> tuple[int, str, str]:
    """`assessment add` of `answer`, written."""
    file = repo / ".git" / "answer.json"
    file.write_text(json.dumps(answer))
    base = ("assessment", "add", "--answer", str(file), "--by", "agent:a", "--write")
    return said(repo, *base, *more)


def opine(repo: Path, record_id: str, **over: object) -> str:
    """Record an opinion; its id."""
    before = set(opinions(repo))
    status, _, err = add(repo, filled(repo, record_id, **over), "--new-maker")
    assert status == 0, err
    return str((set(opinions(repo)) - before).pop())


def object_to(repo: Path, record_id: str, **over: object) -> str:
    """Record a disagreement; its id."""
    return opine(repo, record_id, **({"verdict": "disagree", "confidence": 20} | over))


def opinions(repo: Path) -> dict[str, Path]:
    """The assessment files by id."""
    return {f.stem: f for f in (repo / "facts" / "assessments").glob("*.json")}


def settle(repo: Path, assessment_id: str, meaning: str, by: str = "agent:a") -> int:
    """`assessment settle`, written; its exit status."""
    base = ("assessment", "settle", assessment_id, "--as", meaning, "--by", by)
    return said(repo, *base, "--reason", "Because.", "--write")[0]


def group(repo: Path, record_id: str) -> str | None:
    """The record's group in `assessment list --all`, or None when it is not listed."""
    status, out, _ = said(repo, "assessment", "list", "--all", "--limit", "0", "--json")
    assert status == 0
    found = [r["group"] for r in json.loads(out)["records"] if r["id"] == record_id]
    return found[0] if found else None


def outputs(repo: Path) -> dict[str, tuple[int, str, str]]:
    """What every command that reads records prints, `prime` and `assessment` apart."""
    runs = [
        (kind, "list", *more) for kind in ("fact", "finding", "check") for more in ((), ("--json",))
    ]
    folders = {"open": "fact", "closed": "fact", "findings": "finding", "checks": "check"}
    runs += [
        (kind, "show", f.stem)
        for folder, kind in folders.items()
        for f in sorted((repo / "facts" / folder).glob("*.json"))
    ]
    found = {" ".join(argv): said(repo, *argv) for argv in runs}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = main(["doctor", str(repo)])
    return found | {"doctor": (status, out.getvalue(), "")}


TODAY = date(2026, 5, 2)
