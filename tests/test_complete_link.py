from argparse import Namespace
from pathlib import Path

import pytest
from sample_link import LINK

import tadu.complete_link
from tadu.complete_link import complete_link
from tadu.remote_tip import RemoteTip


def test_a_link_held_by_what_was_pushed_asks_nothing_more(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tip = RemoteTip(Path(), "main", "0" * 40, "")
    # no workspace, paths or providers: a held link must not reach any of them
    monkeypatch.setattr(tadu.complete_link, "source_scope", lambda _: (None, tip, None, {}))
    monkeypatch.setattr(tadu.complete_link, "held_since_read", lambda *_: "why")
    row = complete_link(Namespace(), LINK, set(), {})
    assert (row.code, row.person, row.detail) == ("held", True, "why")
