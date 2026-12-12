"""A fresh fact id."""

from __future__ import annotations

import uuid


def new_fact_id() -> str:
    """Return a new f- and lowercase UUID4 id."""
    return f"f-{uuid.uuid4()}"
