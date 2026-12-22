"""Pattern for a mark: a random UUID as a URN."""

from __future__ import annotations

import re

SOURCE_MARK_PATTERN = re.compile(
    r"urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}"
)
