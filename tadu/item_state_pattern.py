"""Pattern for a top-level checklist item of any state, with its optional day; a byte order mark may precede it."""

from __future__ import annotations

import re

ITEM_STATE_PATTERN = re.compile(r"^\ufeff?- \[( |~|!|x|-)\] (?:(\d{4}-\d{2}-\d{2}) — )?(.*)$")
