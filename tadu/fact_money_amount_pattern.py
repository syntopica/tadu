"""Pattern for a money amount: optional minus, digits, up to two decimals."""

from __future__ import annotations

import re

FACT_MONEY_AMOUNT_PATTERN = re.compile(r"-?\d+(\.\d{1,2})?")
