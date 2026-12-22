import argparse
from pathlib import Path

import pytest

from tadu.failed_if_interrupted import failed_if_interrupted
from tadu.read_settle_status import read_settle_status


def test_only_an_exception_saves(tmp_path: Path) -> None:
    args = argparse.Namespace(workspace=str(tmp_path), write=True)
    with failed_if_interrupted(args):
        pass
    assert read_settle_status(tmp_path) is None
    with pytest.raises(MemoryError), failed_if_interrupted(args):
        raise MemoryError
    saved = read_settle_status(tmp_path)
    assert saved is not None
    assert (saved.result, saved.links, saved.person) == ("failed", 0, 0)
