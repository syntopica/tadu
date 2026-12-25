"""The error a command stops with when tasks are in both backlog folders."""

from __future__ import annotations


class TwoBacklogsError(Exception):
    """A repository with tasks in .tadu/ and in todo/; the command exits 2."""
