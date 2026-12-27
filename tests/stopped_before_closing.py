"""A move stopped once every copy is written, before the first task closes."""

from collections.abc import Iterator
from contextlib import contextmanager

import pytest

import tadu.save_moves
from tadu.save_task import save_task


@contextmanager
def stopped_before_closing(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """The move run inside is interrupted there; afterwards moves work again."""

    def stopping(*args: object, write: bool, copy: object = None) -> str:
        if write and args[2] is not None:
            raise KeyboardInterrupt
        return save_task(*args, write=write, copy=copy)  # type: ignore[arg-type]

    with monkeypatch.context() as patch:
        patch.setattr(tadu.save_moves, "save_task", stopping)
        with pytest.raises(KeyboardInterrupt):
            yield
