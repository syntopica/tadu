import os
import signal
import subprocess
import sys
import threading
import time
from contextlib import suppress
from pathlib import Path

import pytest

from tadu.program_error import ProgramError
from tadu.run_program import run_program
from tadu.stop_program import stop_program

HOLDER = (
    "import subprocess, sys; "
    "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep({})']); print('x')"
)


def python(script: str) -> tuple[str, ...]:
    return (sys.executable, "-c", script)


def test_a_child_holding_the_pipe_does_not_outlive_the_limit(tmp_path: Path) -> None:
    start = time.monotonic()
    with pytest.raises(ProgramError, match="no answer within 1 second"):
        run_program(python(HOLDER.format(30)), tmp_path, seconds=1)
    assert time.monotonic() - start < 10


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no process groups")
def test_a_stopped_program_takes_its_children_with_it(tmp_path: Path) -> None:
    pid_file = tmp_path / "pid"
    # the child itself causes the stop, so however loaded the machine, it is running by then
    child = (
        "import os, pathlib, time; "
        f"pathlib.Path({str(pid_file)!r}).write_text(str(os.getpid())); "
        "print('x' * 2000, flush=True); time.sleep(60)"
    )
    script = f"import subprocess, sys; subprocess.Popen([sys.executable, '-c', {child!r}])"
    with pytest.raises(ProgramError, match="more than 1000 bytes"):
        run_program(python(script), tmp_path, seconds=20, limit=1000)
    assert pid_file.exists()
    pid = int(pid_file.read_text())
    end = time.monotonic() + 5  # well before the child ends by itself
    with suppress(ProcessLookupError):  # raised once the child is gone
        while time.monotonic() < end:
            os.kill(pid, 0)
            time.sleep(0.05)
        os.kill(pid, signal.SIGKILL)
        pytest.fail("the child outlived the program that was stopped")


def test_output_status_and_input(tmp_path: Path) -> None:
    script = "import sys; print(sys.stdin.read()); print('no', file=sys.stderr); sys.exit(3)"
    done = run_program(python(script), tmp_path, b"hi", seconds=20)
    assert (done.code, done.out.split(), done.err.split()) == (3, [b"hi"], [b"no"])


def test_it_runs_in_the_directory_and_environment_given(tmp_path: Path) -> None:
    env = {**os.environ, "INVENTED": "yes"}
    script = "import os; print(os.getcwd()); print(os.environ['INVENTED'])"
    done = run_program(python(script), tmp_path, seconds=20, env=env)
    assert done.out.decode().splitlines() == [str(tmp_path.resolve()), "yes"]


def test_input_that_is_never_read_is_no_error(tmp_path: Path) -> None:
    done = run_program(python("pass"), tmp_path, b"x" * 4_000_000, seconds=20)
    assert done.code == 0


def test_the_limit_covers_writing_the_input(tmp_path: Path) -> None:
    with pytest.raises(ProgramError, match="no answer within 1 second"):
        run_program(python("import time; time.sleep(30)"), tmp_path, b"x" * 4_000_000, seconds=1)


def test_the_limit_covers_the_wait_for_the_exit(tmp_path: Path) -> None:
    script = "import os, time; os.close(1); os.close(2); time.sleep(30)"
    with pytest.raises(ProgramError, match=r"no answer within 1\.5 seconds"):
        run_program(python(script), tmp_path, seconds=1.5)


@pytest.mark.parametrize("stream", ["stdout", "stderr"])
def test_endless_output_is_stopped(tmp_path: Path, stream: str) -> None:
    script = f"import sys\nwhile True: print('x' * 99, file=sys.{stream})"
    start = time.monotonic()
    with pytest.raises(ProgramError, match="more than 1000 bytes") as caught:
        run_program(python(script), tmp_path, seconds=20, limit=1000)
    assert caught.value.flooded
    assert time.monotonic() - start < 10


def test_output_of_exactly_the_limit_is_kept(tmp_path: Path) -> None:
    script = "import sys; sys.stdout.write('x' * 1000)"
    assert len(run_program(python(script), tmp_path, seconds=20, limit=1000).out) == 1000


def test_a_program_that_is_not_there(tmp_path: Path) -> None:
    with pytest.raises(ProgramError, match="cannot run") as caught:
        run_program((str(tmp_path / "none"),), tmp_path, seconds=1)
    assert not caught.value.flooded


def test_an_argument_no_program_can_take(tmp_path: Path) -> None:
    with pytest.raises(ProgramError, match="cannot run"):
        run_program((sys.executable, "a\0b"), tmp_path, seconds=1)


def test_an_interrupted_wait_ends_the_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ended: list[subprocess.Popen[bytes]] = []

    def stop(process: subprocess.Popen[bytes]) -> None:
        ended.append(process)
        stop_program(process)

    def interrupted(*_: object) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("tadu.run_program.stop_program", stop)
    monkeypatch.setattr(threading.Thread, "join", interrupted)
    with pytest.raises(KeyboardInterrupt):
        run_program(python("import time; time.sleep(30)"), tmp_path, seconds=20)
    assert ended[0].returncode is not None


def test_windows_stops_waiting_for_pipes_a_child_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    start = time.monotonic()
    with pytest.raises(ProgramError, match="no answer within 1 second"):
        run_program(python(HOLDER.format(4)), tmp_path, seconds=1)
    assert time.monotonic() - start < 3.5
