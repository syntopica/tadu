from pathlib import Path

import pytest

from tadu.print_fact_saved import print_fact_saved


def test_written(capsys: pytest.CaptureFixture[str]) -> None:
    print_fact_saved("add", Path("f.json"), write=True)
    assert capsys.readouterr().out == "tadu fact add: wrote f.json\n"


def test_dry_run(capsys: pytest.CaptureFixture[str]) -> None:
    print_fact_saved("add", Path("f.json"), write=False)
    assert capsys.readouterr().out == "tadu fact add: would write f.json (dry run: add --write)\n"
