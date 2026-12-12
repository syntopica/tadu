"""Check the envelope and text keys of a fact: tadu, title, statement, created_by."""

from __future__ import annotations

from tadu.is_filled_text import is_filled_text


def fact_text_problems(fact: dict[str, object]) -> tuple[str, ...]:
    """Problems named by key, for the keys whose presence alone is not enough."""
    out: list[str] = []
    version = fact.get("tadu")
    if "tadu" in fact and (type(version) is not int or str(version) != "2"):
        out.append("tadu: must be the integer 2")
    title = fact.get("title")
    if "title" in fact and not (is_filled_text(title) and "\n" not in str(title)):
        out.append("title: must be one non-blank line")
    statement = fact.get("statement")
    if "statement" in fact and not (
        isinstance(statement, list) and statement and all(isinstance(s, str) for s in statement)
    ):
        out.append("statement: must be a non-empty list of strings")
    if "created_by" in fact and not is_filled_text(fact["created_by"]):
        out.append("created_by: must be a non-blank string")
    return tuple(out)
