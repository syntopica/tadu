import json
from pathlib import Path

import pytest
from adopt_argv import adopt_argv
from fake_provider import fake_provider
from git_repo import commit, git
from sample_task import sample_id, sample_task
from source_workspace import source_workspace

import tadu.provider_answer
import tadu.publish_adoption
from tadu.canonical_task_text import canonical_task_text
from tadu.cli import main
from tadu.publish_link import publish_link
from tadu.run_program import run_program

ITEM: dict[str, object] = {"state": "open", "revision": "r1"}
SLEEPS = "import time\ntime.sleep(30)\n"
ITEMS: dict[str, dict[str, object]] = {
    "completed": {"state": "completed", "revision": "r1"},
    "missing": {"state": "missing"},
    "unknown": {"state": "unknown"},
}


def refused(work: object, argv: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    """Exit 2, no task and no link; what stderr said."""
    assert main([*argv, "--write"]) == 2
    assert work.links() == ()  # type: ignore[attr-defined]
    assert work.open_tasks("shop") == []  # type: ignore[attr-defined]
    return capsys.readouterr().err


@pytest.mark.parametrize("state", ITEMS)
def test_a_source_that_is_not_open(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], state: str
) -> None:
    work = source_workspace(tmp_path, {"a": ITEMS[state]})
    assert state in refused(work, adopt_argv(work), capsys)


def test_a_provider_failure(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    fake_provider(work.provider, {}, exit_code=3)
    assert "exit status 3" in refused(work, adopt_argv(work), capsys)


def test_a_task_that_cannot_be_linked(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    work.push_task("shop", sample_task(1, "done"))
    (work.repositories["shop"] / ".tadu" / "open").mkdir(exist_ok=True)
    for task, said in ((sample_id(1), "is done"), (sample_id(9), "no such task")):
        assert said in refused(work, adopt_argv(work, task=task), capsys)
    stray = work.repositories["shop"] / ".tadu" / "open" / f"{sample_id(2)}.json"
    stray.write_text(canonical_task_text(sample_task(2, "done")))
    assert main([*adopt_argv(work, task=sample_id(2)), "--write"]) == 2
    assert "not an open and valid task" in capsys.readouterr().err
    assert work.links() == ()


def test_every_other_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    argv, shop = adopt_argv(work), work.repositories["shop"]
    local = work.root / "tadu-workspace.local.toml"
    assert "no provider mail" in refused(work, ["--no-config", *argv], capsys)
    assert "not a repository" in refused(work, adopt_argv(work, "nope"), capsys)
    with_option = [*adopt_argv(work, task=sample_id(1)), "--priority", "high"]
    assert "takes no" in refused(work, with_option, capsys)
    paths = local.read_text()
    local.write_text("version = 1\n")
    assert "no checkout" in refused(work, argv, capsys)
    local.write_text(paths)
    url = git(shop, "remote", "get-url", "origin").strip()
    git(shop, "remote", "remove", "origin")
    assert "repository shop" in refused(work, argv, capsys)
    git(shop, "remote", "add", "origin", url)
    for role in ("AUTHOR", "COMMITTER"):
        with monkeypatch.context() as identity:
            other = "COMMITTER" if role == "AUTHOR" else "AUTHOR"
            identity.delenv("EMAIL", raising=False)
            identity.setenv(f"GIT_{other}_NAME", "Ana")
            identity.setenv(f"GIT_{other}_EMAIL", "ana@example.com")
            git(work.root, "config", "user.useConfigOnly", "true")
            name = git(work.root, "config", "user.name").strip()
            git(work.root, "config", "--unset", "user.name")
            assert "no git identity" in refused(work, argv, capsys)
            git(work.root, "config", "user.name", name)
    reading = (work.root / "tadu-workspace.toml").read_text()
    reading = reading.replace('key = "shop"\n', 'key = "shop"\naccess = "read"\n')
    commit(work.root, {"tadu-workspace.toml": reading}, "Read only")
    git(work.root, "push", "-q", "origin", "main")
    assert "allows read only" in refused(work, argv, capsys)


def test_a_todo_md_backlog_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    shop = work.repositories["shop"]
    (shop / ".tadu" / "tadu.json").unlink()
    (shop / "TODO.md").write_text("# TODO\n")
    assert main([*adopt_argv(work), "--write"]) == 2
    assert "no .tadu/tadu.json" in capsys.readouterr().err
    assert work.links() == ()
    assert not (shop / ".tadu" / "open").exists()


def test_a_json_dry_run_names_similar_tasks_on_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    work.push_task("shop", sample_task(1, title="Prepare the quote"))
    assert main([*adopt_argv(work), "--json"]) == 0
    out, err = capsys.readouterr()
    assert json.loads(out)["written"] is False
    assert sample_id(1)[:10] in err
    assert work.links() == ()


# what the provider holds or answers after the link is published (None: it hangs), and the warning
SECOND: dict[str, tuple[dict[str, object] | None, str]] = {
    "completed": ({"items": {"a": {"state": "completed", "revision": "r2"}}}, "meanwhile"),
    "missing": ({"items": {}}, "could not be checked again: the provider says it is missing"),
    "bad answer": ({"items": {}, "answer": "nope"}, "could not be checked again"),
    "timeout": (None, "could not be checked again"),
}


@pytest.mark.parametrize("case", SECOND)
def test_the_second_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], case: str
) -> None:
    after, said = SECOND[case]
    work = source_workspace(tmp_path, {"a": ITEM})

    def publish_then_change(*args: object) -> object:
        published = publish_link(*args)  # type: ignore[arg-type]
        if after is None:
            (work.provider / "provider.py").write_text(SLEEPS)
            monkeypatch.setattr(
                tadu.provider_answer,
                "run_program",
                lambda argv, cwd, data, **_: run_program(argv, cwd, data, seconds=1),
            )
        else:
            fake_provider(work.provider, **after)  # type: ignore[arg-type]
        return published

    monkeypatch.setattr(tadu.publish_adoption, "publish_link", publish_then_change)
    assert main([*adopt_argv(work), "--write"]) == 0
    assert said in capsys.readouterr().err
    assert len(work.links()) == 1


@pytest.mark.parametrize("state", ["done", "cancelled"])
def test_a_task_the_remote_has_closed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], state: str
) -> None:
    work = source_workspace(tmp_path, {"a": ITEM})
    checkout = work.repositories["shop"]
    work.push_task("shop", sample_task(1))
    (checkout / ".tadu" / "open" / f"{sample_id(1)}.json").unlink()
    work.push_task("shop", sample_task(1, state))
    git(checkout, "reset", "-q", "--hard", "HEAD~1")
    argv = adopt_argv(work, task=sample_id(1))
    for extra in ((), ("--write",)):
        assert main([*argv, *extra]) == 2
        assert f"is {state} on the remote of shop" in capsys.readouterr().err
    assert work.links() == ()
    assert work.open_tasks("shop") == [sample_task(1)]
