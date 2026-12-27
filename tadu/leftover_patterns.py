"""The names of what a tadu write that stopped halfway leaves behind."""

from __future__ import annotations

import re

from tadu.item_cache_settings import CACHE_FILE

# write_temp_sibling names: "." + target name + "." + 8 of [a-z0-9_] + ".tmp"
ROOT_TEMPORARY = re.compile(r"\.(?:TODO\.md|TODO_LOG\.md|AGENTS\.md|CLAUDE\.md)\.[a-z0-9_]{8}\.tmp")
TASK_TEMPORARY = re.compile(r"\..+\.json\.[a-z0-9_]{8}\.tmp")
REPOSITORY_TEMPORARY = re.compile(f"{ROOT_TEMPORARY.pattern}|{TASK_TEMPORARY.pattern}")
# write_item_cache names: the cache file name + "." + 8 hexadecimal digits + ".tmp"
# (older versions: the process id)
CACHE_TEMPORARY = re.compile(rf"{CACHE_FILE.pattern}\.(?:\d+|[0-9a-f]{8})\.tmp")
MIGRATION_STAGING = ".todo.migrating"
# A temporary file lives for the milliseconds of one write; one this old was left by a write
# that was killed, and is removed by the next write to its folder.
STALE_SECONDS = 60
