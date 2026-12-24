"""Collect the tests without coverage's tracer, which doubles the time that takes."""

import importlib
import pkgutil
from collections.abc import Iterator
from contextlib import contextmanager

from coverage import Coverage

import tadu


@contextmanager
def coverage_paused() -> Iterator[None]:
    """Stop measuring for the block, every module of tadu imported and measured before it.

    A line of tadu that only runs inside the block counts as not covered, never as covered.
    """
    measuring = Coverage.current()
    if measuring is None:
        yield
        return
    for module in pkgutil.walk_packages(tadu.__path__, "tadu."):
        importlib.import_module(module.name)
    measuring.stop()
    try:
        yield
    finally:
        measuring.start()
