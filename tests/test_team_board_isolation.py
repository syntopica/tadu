"""What a person can push to a repository never shows them the server it is checked out on."""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fact_dir import MANIFEST
from fake_github import FakeGithub, fake_github
from git_repo import commit, git_repo
from sample_fact_tree import A
from sample_task import sample_task
from task_backlog import task_backlog
from team_board import call, serve_team_board, sign_in_as
from team_workspace import team_workspace
from test_team_board_calls import answer, operate

from tadu.cli import main
from tadu.fact_layout import FACT_MANIFEST


@pytest.fixture
def github() -> Iterator[FakeGithub]:
    with fake_github({"Ana-Dev": {"acme/shop"}}) as fake:
        yield fake


def test_no_answer_names_a_directory_of_the_server(tmp_path: Path, github: FakeGithub) -> None:
    root = team_workspace(tmp_path)
    (root / "shop" / "TODO.md").write_text("- [ ] shop item.\n- [ ] shop item.\n- [?] odd\n")
    with serve_team_board(root, github, allow="write") as board:
        ana = sign_in_as(board, "Ana-Dev")
        for name in ("list", "next", "prime", "doctor", "changes", "feed"):
            for json_too in ({}, {"json": True}):
                seen = json.dumps(answer(operate(board, name, json_too, ana)))
                assert str(tmp_path) not in seen, name
        wrong = answer(operate(board, "show", {"id": "nothing"}, ana))
        assert wrong["code"] != 0
        assert str(tmp_path) not in json.dumps(wrong)
        assert str(tmp_path).encode() not in call(board, "GET", "/api/cards", ana).body


@pytest.mark.parametrize("linked", ["TODO.md", ".tadu", ".tadu/open/t-x.json"])
def test_a_backlog_linked_out_of_its_checkout_is_not_read(
    tmp_path: Path, github: FakeGithub, linked: str
) -> None:
    root = team_workspace(tmp_path)
    secret = task_backlog(tmp_path / "private", [sample_task(1, title="Payroll")])
    (secret / "TODO.md").write_text("- [ ] Payroll.\n")
    (root / "shop" / "TODO.md").unlink()
    if linked == ".tadu/open/t-x.json":
        task_backlog(root / "shop", [sample_task(2)])
        target = next((secret / ".tadu" / "open").iterdir())
    else:
        target = secret / linked
    (root / "shop" / linked).symlink_to(target)
    with serve_team_board(root, github, allow="write") as board:
        ana = sign_in_as(board, "Ana-Dev")
        cards = call(board, "GET", "/api/cards", ana)
        assert cards.status == 200
        assert b"a symbolic link leads its backlog out of it" in cards.body
        for name, args in (("list", {}), ("doctor", {}), ("show", {"id": "Payroll"})):
            assert "Payroll." not in json.dumps(answer(operate(board, name, args, ana))), name
        assert b"Payroll" not in cards.body
    assert github.git.created == []


def test_an_evidence_root_of_the_server_is_not_read(
    tmp_path: Path, github: FakeGithub, capsys: pytest.CaptureFixture[str]
) -> None:
    root = team_workspace(tmp_path)
    (tmp_path / "private").mkdir()
    (tmp_path / "private" / "notes.md").write_text(f"rent [[fact:{A}]]\n")
    manifest = MANIFEST | {
        "evidence_roots": {"private": str(tmp_path / "private")},
        "scan": ["private:**/*.md"],
    }
    commit(git_repo(root / "shop"), {f"facts/{FACT_MANIFEST}": json.dumps(manifest)}, "facts")
    with serve_team_board(root, github) as board:
        ana = sign_in_as(board, "Ana-Dev")
        seen = json.dumps(answer(operate(board, "doctor", {}, ana)))
    assert "notes.md" not in seen
    main(["doctor", str(root / "shop")])
    assert "notes.md" in capsys.readouterr().out  # its own checkout reads it


def test_a_name_that_changed_hands_gets_no_proposal(tmp_path: Path, github: FakeGithub) -> None:
    root = team_workspace(tmp_path)
    github.git.seed("acme/shop", {"TODO.md": (root / "shop" / "TODO.md").read_bytes()})
    github.git.pushers["acme/shop"] = {"Ana-Dev"}
    with serve_team_board(root, github, allow="write") as board:
        ana = sign_in_as(board, "Ana-Dev")
        assert call(board, "GET", "/api/cards", ana).status == 200  # the board learns its id
        github.repo_ids["acme/shop"] = 999
        mark = {"match": "shop item", "repository": "shop", "state": "blocked", "note": "x"}
        seen = answer(operate(board, "mark", mark, ana))
    assert seen["code"] != 0
    assert "GitHub gives this name to another repository" in json.dumps(seen)
    assert github.git.created == []
