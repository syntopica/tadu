from pathlib import Path

import pytest

from tadu.evidence_error import EvidenceError
from tadu.resolved_path import resolved_path


def test_a_path_is_resolved(tmp_path: Path) -> None:
    assert resolved_path(tmp_path / "a" / "..", "V009", "x") == tmp_path.resolve()


@pytest.mark.parametrize(
    "error", [RuntimeError("Symlink loop"), OSError(40, "loop"), ValueError("nul")]
)
def test_a_path_that_cannot_be_resolved_raises_the_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    def resolve(*_args: object, **_kwargs: object) -> Path:
        raise error

    monkeypatch.setattr(Path, "resolve", resolve)
    with pytest.raises(EvidenceError, match=r"evidence root .* cannot be resolved") as raised:
        resolved_path(tmp_path, "V009", "evidence root")
    assert raised.value.code == "V009"
