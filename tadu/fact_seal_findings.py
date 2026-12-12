"""The findings of a verified fact's seal: V006 and V010."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_seal import fact_seal
from tadu.finding import Finding

if TYPE_CHECKING:
    from pathlib import Path


def fact_seal_findings(path: Path, data: dict[str, object]) -> tuple[Finding, ...]:
    """V006 when the recomputed seal differs; V010 for an algorithm this tadu does not know."""
    seal = data.get("seal")
    if data.get("state") != "verified" or not isinstance(seal, str):
        return ()
    if not seal.startswith("sha256:"):
        message = f"seal {seal.split(':')[0]} is an unknown algorithm: not checked"
        return (Finding("V010", "warning", str(path), 0, message),)
    if seal != fact_seal(data):
        return (Finding("V006", "error", str(path), 0, "seal does not match the content"),)
    return ()
