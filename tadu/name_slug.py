"""The slug of a display name."""

from __future__ import annotations

import re


def name_slug(name: str) -> str:
    """`Launch week` as `launch-week`; empty when the name has no letter or digit a slug can hold."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
