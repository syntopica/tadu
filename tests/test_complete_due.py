import sys
from dataclasses import replace
from pathlib import Path

import pytest
from fake_provider import fake_provider
from sample_link import LINK

import tadu.complete_due
from tadu.complete_due import complete_due
from tadu.provider import Provider


def test_a_completion_and_what_can_go_wrong(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    command = fake_provider(tmp_path, {"a": {"state": "open", "revision": "r1"}})
    allowed = Provider("mail", tuple(command), (tmp_path,))
    refused = complete_due(tmp_path, LINK, {"mail": replace(allowed, auto=())})
    assert (refused.code, refused.person) == ("due", True)
    assert not (tmp_path / "requests.jsonl").exists()
    assert complete_due(tmp_path, LINK, {}).code == "due"
    assert complete_due(tmp_path, LINK, {"mail": allowed}).code == "completed"
    assert complete_due(tmp_path, LINK, {"mail": allowed}).code == "held"
    silent = replace(allowed, command=(sys.executable, "-c", "raise SystemExit(3)"))
    failed = complete_due(tmp_path, LINK, {"mail": silent})
    assert failed.code == "outcome_unknown"
    assert "exit status 3" in failed.detail

    def no_scratch(*_: object) -> object:
        msg = "no space left"
        raise OSError(msg)

    monkeypatch.setattr(tadu.complete_due, "complete_source", no_scratch)
    assert complete_due(tmp_path, LINK, {"mail": allowed}).code == "outcome_unknown"
