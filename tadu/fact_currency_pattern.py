"""Pattern for a currency code."""

from __future__ import annotations

import re

FACT_CURRENCY_PATTERN = re.compile(r"[A-Z]{3}")
