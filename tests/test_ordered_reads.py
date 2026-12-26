import threading
from contextvars import ContextVar

import pytest

from tadu.ordered_reads import ordered_reads

SEEN: ContextVar[str] = ContextVar("SEEN", default="nothing")


def test_the_answers_keep_the_order_and_the_context() -> None:
    SEEN.set("set")
    first_waits = threading.Event()

    def read(root: int) -> tuple[int, str]:
        if root == 0:
            assert first_waits.wait(10)
        first_waits.set()
        return root, SEEN.get()

    assert ordered_reads(read, (0, 1, 2)) == [(0, "set"), (1, "set"), (2, "set")]


def test_one_root_is_read_in_the_calling_thread() -> None:
    assert ordered_reads(lambda _: threading.current_thread(), ("a",)) == [
        threading.current_thread()
    ]
    assert ordered_reads(str, ()) == []


def test_an_error_reaches_the_caller() -> None:
    with pytest.raises(ValueError, match="invalid literal"):
        ordered_reads(int, ("1", "x"))
