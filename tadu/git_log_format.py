"""The commit header tadu asks `git log` for."""

from __future__ import annotations

# NUL is the one character a name or a subject cannot hold
GIT_LOG_FORMAT = "--format=%H%x00%P%x00%aI%x00%an%x00%s"
# whatever i18n.logOutputEncoding says, tadu reads UTF-8
LOG_ENCODING = "--encoding=UTF-8"
