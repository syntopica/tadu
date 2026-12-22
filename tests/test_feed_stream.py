import os

from tadu.feed_stream import feed_stream


def test_the_data_is_written_and_the_stream_closed() -> None:
    read, write = os.pipe()
    stream = os.fdopen(write, "wb")
    feed_stream(stream, b"hi")
    with os.fdopen(read, "rb") as other:
        assert other.read() == b"hi"
    assert stream.closed


def test_a_reader_that_left_is_no_error() -> None:
    read, write = os.pipe()
    os.close(read)
    stream = os.fdopen(write, "wb")
    feed_stream(stream, b"x" * 100_000)
    assert stream.closed
