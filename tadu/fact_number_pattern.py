"""Pattern for a number held as a decimal string."""

from __future__ import annotations

import re

FACT_NUMBER_PATTERN = re.compile(r"-?\d+(\.\d+)?")
