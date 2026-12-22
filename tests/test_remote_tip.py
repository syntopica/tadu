from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from tadu.remote_tip import RemoteTip


def test_a_tip_cannot_be_changed() -> None:
    tip = RemoteTip(Path("shop"), "main", "abc", "")
    with pytest.raises(FrozenInstanceError):
        tip.commit = "def"  # type: ignore[misc]
