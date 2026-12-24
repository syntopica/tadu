"""Pattern for a fact id: f- and a lowercase UUID4."""

from __future__ import annotations

import re

FACT_ID_PATTERN = re.compile(
    r"^f-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\Z"
)
