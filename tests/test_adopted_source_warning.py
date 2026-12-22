from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.adopted_source_warning import adopted_source_warning
from tadu.provider import Provider


@pytest.mark.parametrize(
    ("state", "said"),
    [("open", None), ("completed", "completed meanwhile"), ("unknown", "says it is unknown")],
)
def test_by_state(tmp_path: Path, state: str, said: str | None) -> None:
    item = {"state": state, "revision": "r1"}
    command = fake_provider(tmp_path, {"a": item})
    warning = adopted_source_warning(Provider("mail", tuple(command), ()), "a")
    assert warning is None if said is None else said in str(warning)


def test_a_provider_that_fails(tmp_path: Path) -> None:
    command = fake_provider(tmp_path, {}, exit_code=1)
    warning = adopted_source_warning(Provider("mail", tuple(command), ()), "a")
    assert "could not be checked again" in str(warning)
