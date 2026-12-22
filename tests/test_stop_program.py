import subprocess
import sys

import pytest

from tadu.stop_program import stop_program


@pytest.mark.parametrize("platform", [sys.platform, "win32"])
def test_the_program_is_ended(monkeypatch: pytest.MonkeyPatch, platform: str) -> None:
    sleep = (sys.executable, "-c", "import time; time.sleep(30)")
    with subprocess.Popen(sleep, start_new_session=True) as process:  # noqa: S603
        monkeypatch.setattr(sys, "platform", platform)
        stop_program(process)
        assert process.wait(10) != 0


def test_a_program_already_gone_is_no_error() -> None:
    with subprocess.Popen((sys.executable, "-c", "pass"), start_new_session=True) as process:
        process.wait(20)
        stop_program(process)
    assert process.returncode == 0
