import io
import os

from tadu.collect_stream import collect_stream


def filled(data: bytes) -> io.BufferedReader:
    read, write = os.pipe()
    with os.fdopen(write, "wb") as other:
        other.write(data)
    return os.fdopen(read, "rb")


def test_everything_is_kept_and_the_stream_closed() -> None:
    stream, into, stopped = filled(b"abc"), bytearray(), list[bool]()
    collect_stream(stream, into, 3, lambda: stopped.append(True))
    assert (bytes(into), stopped, stream.closed) == (b"abc", [], True)


def test_reading_ends_once_past_the_limit() -> None:
    stream, into, stopped = filled(b"x" * 2000), bytearray(), list[bool]()
    collect_stream(stream, into, 10, lambda: stopped.append(True))
    assert stopped == [True]
    assert 10 < len(into) <= 2000
    assert stream.closed
