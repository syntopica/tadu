"""The folder that holds a fact in each lifecycle state."""

from __future__ import annotations

from tadu.fact_layout import FACT_CLOSED, FACT_OPEN

FACT_FOLDER: dict[str, str] = {
    "claimed": FACT_OPEN,
    "verified": FACT_CLOSED,
    "refuted": FACT_CLOSED,
    "dropped": FACT_CLOSED,
}
