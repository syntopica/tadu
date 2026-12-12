"""The command-line flag of a source field."""

from __future__ import annotations


def fact_option_flag(field: str) -> str:
    """`--version-date` for `version_date`; `by` is `--attested-by`, as `--by` names the actor."""
    return "--attested-by" if field == "by" else "--" + field.replace("_", "-")
