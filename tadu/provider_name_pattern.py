"""What a provider may be called."""

from __future__ import annotations

import re

PROVIDER_NAME_PATTERN = re.compile(r"[a-z][a-z0-9-]*")
