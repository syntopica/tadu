"""Convert one tadu v1 item into a task (format v2)."""

from __future__ import annotations

import re

from tadu.is_category_prefix import is_category_prefix
from tadu.item_state_pattern import ITEM_STATE_PATTERN
from tadu.legacy_closing_fields import legacy_closing_fields
from tadu.name_slug import name_slug
from tadu.open_bullet_notes import open_bullet_notes
from tadu.read_v1_continuation import read_v1_continuation
from tadu.split_blocker import split_blocker
from tadu.split_bold_title import BOLD_LEAD, split_bold_title
from tadu.split_long_title import split_long_title
from tadu.stable_task_id import stable_task_id
from tadu.task_defaults import UNKNOWN_CATEGORY, UNKNOWN_PRIORITY
from tadu.task_format_version import TASK_FORMAT_VERSION
from tadu.unique_in_order import unique_in_order
from tadu.v1_field_keys import v1_field_keys
from tadu.v1_head import v1_head

STATES = {" ": "pending", "~": "in_progress", "!": "blocked", "x": "done", "-": "cancelled"}
UNDATED = "The log gave no closing day, so it is closed on the day it was migrated."
CATEGORY = re.compile(r"^\*\*([^*\n]+):\*\* ")


def v1_task(
    block: tuple[str, ...], section: str | None, source: str, prose: tuple[str, ...] = ()
) -> tuple[dict[str, object], str]:
    """The task and the display name of its category (the **Category:** prefix, else the section).

    Unknown values get the defaults: category general, type untriaged, priority untriaged. An
    item without a valid ID gets a stable one derived from `source` (file and position) and its title.
    A field format 2 has no key for stays in the notes as its line (see v1_field_keys). A task
    has no key for the section's prose, so it opens the notes, as text whatever it says.
    """
    match = ITEM_STATE_PATTERN.match(block[0])
    marker, day, text = match.groups() if match else (" ", None, block[0])
    prefix = CATEGORY.match(text)
    if prefix and not is_category_prefix(prefix.group(1)):
        prefix = None
    shown = prefix.group(1) if prefix else section or "General"
    body = (text[prefix.end() :] if prefix else text).strip()
    # a bold lead is the title, so the line it starts wraps into the notes as one paragraph
    body, rest = v1_head(body, block[1:]) if BOLD_LEAD.match(body) else (body, block[1:])
    bold_title, bold_rest = split_bold_title(body)
    title, lead = split_long_title(bold_title.removesuffix(":"))
    lead = " ".join(part for part in (lead, bold_rest) if part)
    parts = read_v1_continuation(rest)
    kept = open_bullet_notes(parts.bullets) if marker in " ~!" else []
    parts.notes += ([""] if parts.notes and kept else []) + kept
    notes = [lead, *([""] if parts.notes else []), *parts.notes] if lead else parts.notes
    fields, bullets, state = parts.fields, parts.bullets, STATES[marker]
    keys, unheld = v1_field_keys(fields, state)
    blocker = unblock = ""
    if state == "blocked" and notes:
        blocker, unblock, notes = split_blocker(notes)
    notes = [*prose, *([""] if prose and notes else []), *notes]
    undated = [UNDATED] if state in ("done", "cancelled") and not day else []
    # the section's name, when the item's own category hides it
    hidden = [f"Section: {section}"] if section and section.lower() != shown.lower() else []
    for line in [*unheld, *hidden, *undated]:  # one paragraph each, as the fields were
        notes = [*notes, *([""] if notes else []), line]
    closing = legacy_closing_fields(
        state,
        day,
        {
            "title": title.rstrip("."),
            "result": " ".join(bullets.get("Result", [])),
            "evidence": [line for line in bullets.get("Evidence", []) if line],
            "resolution": " ".join(bullets.get("Resolution", [])),
        },
    )
    task: dict[str, object] = {
        "tadu": TASK_FORMAT_VERSION,
        "id": stable_task_id(source, title),
        "title": title.rstrip("."),
        "state": state,
        "category": name_slug(shown) or UNKNOWN_CATEGORY,
        "priority": fields.get("Priority", UNKNOWN_PRIORITY),
        "due": fields.get("Due"),
        "assignees": [a.strip() for a in fields.get("Assignees", "").split(",") if a.strip()],
        "blocked_by": parts.blocked_by,
        "blocker": blocker,
        "unblock": unblock,
        "notes": notes,
        "done_when": parts.done_when,
        "created": None if closing["closed"] else day,
        **closing,
        **keys,
        "files": unique_in_order(
            f.lstrip(" `").rstrip(" `.") for f in ", ".join(bullets.get("Files", [])).split(",")
        ),
    }
    return task, shown
