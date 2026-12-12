import io
from pathlib import Path

import pytest

from tadu.git_object_reader import GitObjectReader
from tadu.history_error import HistoryError


class FakeProcess:
    def __init__(self, reply: bytes, *, dead: bool = False, running: bool = True) -> None:
        self.stdin = _Pipe(dead=dead)
        self.stdout = io.BytesIO(reply)
        self.running = running
        self.killed = False
        self.waited = False

    def poll(self) -> int | None:
        return None if self.running else 0

    def kill(self) -> None:
        self.killed = True

    def wait(self) -> int:
        self.waited = True
        return 0


class _Pipe:
    def __init__(self, *, dead: bool) -> None:
        self.dead = dead

    def write(self, data: bytes) -> int:
        if self.dead:
            raise BrokenPipeError
        return len(data)

    def flush(self) -> None:
        return None

    def close(self) -> None:
        return None


def reader_over(monkeypatch: pytest.MonkeyPatch, process: FakeProcess) -> GitObjectReader:
    monkeypatch.setattr("tadu.git_object_reader.git_process", lambda *_a, **_k: process)
    return GitObjectReader(Path())


@pytest.mark.parametrize("reply", [b"", b"garbage\n", b"abc blob x\n", b"abc blob 9\nshort"])
def test_a_garbled_or_cut_answer_is_a_history_error(
    monkeypatch: pytest.MonkeyPatch, reply: bytes
) -> None:
    process = FakeProcess(reply)
    with pytest.raises(HistoryError), reader_over(monkeypatch, process) as reader:
        reader.read("HEAD:x")
    assert process.killed
    assert process.waited


def test_a_dead_process_is_a_history_error(monkeypatch: pytest.MonkeyPatch) -> None:
    process = FakeProcess(b"", dead=True, running=False)
    with pytest.raises(HistoryError, match="stopped"), reader_over(monkeypatch, process) as reader:
        reader.read("HEAD:x")
    assert not process.killed
    assert process.waited
