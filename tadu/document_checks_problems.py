"""Check the shape of the `checks` tadu writes on a document source."""

from __future__ import annotations


def document_checks_problems(checks: object) -> tuple[str, ...]:
    """Problems named `checks`, or `checks.<key>`."""
    if not isinstance(checks, dict):
        return ("checks: must be an object",)
    out = [f"checks.{k}: unknown key" for k in checks if k not in ("hash", "quote", "reason")]
    if checks.get("hash") != "ok":
        out.append("checks.hash: must be ok")
    if checks.get("quote") not in ("found", "found-on-page", "unchecked"):
        out.append("checks.quote: must be found, found-on-page or unchecked")
    if "reason" in checks and not isinstance(checks["reason"], str):
        out.append("checks.reason: must be a string")
    return tuple(out)
