"""Read the persons a manifest declares."""

from __future__ import annotations

from tadu.label_pattern import LABEL_PATTERN
from tadu.read_string_map import read_string_map


def read_persons(raw: object, problems: list[str]) -> dict[str, str]:
    """Slug to display name; `neutral` is taken, since a finding can favour nobody."""
    persons = read_string_map(raw, "persons", problems)
    problems.extend(
        f"persons.{slug}: must be a slug other than neutral"
        for slug in persons
        if slug == "neutral" or not LABEL_PATTERN.fullmatch(slug)
    )
    return persons
