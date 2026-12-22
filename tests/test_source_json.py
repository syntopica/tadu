import json
from pathlib import Path

import pytest
from adopt_argv import adopt_argv
from settle_argv import settle_argv
from source_workspace import source_workspace

from tadu.cli import main

# two spaces, and a zero width space: both are lost by what text output does
IDS = ("a  b", "a\u200bb")


@pytest.mark.parametrize("source_id", IDS)
def test_json_names_the_source_exactly_as_it_is(
    source_id: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    item: dict[str, object] = {"state": "open", "revision": "r1"}
    work = source_workspace(tmp_path, {source_id: item})
    source = f"mail:{source_id}"
    adopt = [source if word == "mail:a" else word for word in adopt_argv(work)]
    for argv in (
        [*adopt, "--write", "--json"],
        settle_argv(work, "--json"),
        ["release", source, "--workspace", str(work.root), "--json"],
    ):
        assert main(argv) in (0, 1)
        printed = capsys.readouterr().out
        assert json.loads(printed)["source"] == source
        # escaped, so nothing reaches the terminal raw
        assert printed.isascii()
