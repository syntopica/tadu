import json
from pathlib import Path

import pytest
from git_repo import commit, git
from meanwhile_gaps import meanwhile_gaps
from meanwhile_workspace import meanwhile_workspace
from provider_requests import provider_requests
from push_link import push_link
from push_links import push_links
from settle_argv import settle_argv
from settle_task import settle_task
from settle_workspace import settle_workspace
from source_state import source_state
from source_workspace import source_workspace
from stale_clone import stale_clone

import tadu.complete_link
import tadu.run_settle
from tadu.cli import main
from tadu.complete_link import complete_link
from tadu.evaluate_links import evaluate_links
from tadu.source_link import SourceLink

OPEN: dict[str, object] = {"state": "open", "revision": "r1"}


def settled_rows(capsys: pytest.CaptureFixture[str]) -> dict[str, tuple[str, str]]:
    rows = map(json.loads, capsys.readouterr().out.splitlines())
    return {row["source"]: (row["code"], row["detail"]) for row in rows}


def test_what_the_provider_does_between_get_and_the_answer(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    items: dict[str, dict[str, object]] = {
        "crash": OPEN | {"crash": True},
        "reopen": OPEN | {"crash": True},
        "moves": OPEN | {"moves": True},
        "no": OPEN | {"refuse": "it has a draft\x1b[2J"},
    }
    work = source_workspace(tmp_path, items)
    made = {source_id: settle_task(number) for number, source_id in enumerate(items, 1)}
    work.push_task("shop", *(task for task, _ in made.values()))
    push_links(work, {name: (f"mail:{name}", linked) for name, (_, linked) in made.items()})
    assert main(settle_argv(work, "--write", "--json")) == 1
    rows = settled_rows(capsys)
    assert {source: code for source, (code, _) in rows.items()} == {
        "mail:crash": "outcome_unknown",
        "mail:reopen": "outcome_unknown",
        "mail:moves": "held",
        "mail:no": "refused",
    }
    assert "the next run will tell" in rows["mail:crash"][1]
    assert rows["mail:no"][1] == "it has a draft[2J"
    assert source_state(work, "moves") == source_state(work, "no") == "open"
    # a person reopens one of the two that were completed
    state = json.loads((work.provider / "state.json").read_text())
    state["items"]["reopen"].update(state="open", revision="r1++")
    (work.provider / "state.json").write_text(json.dumps(state))
    assert main(settle_argv(work, "--write", "--json")) == 1
    rows = settled_rows(capsys)
    assert (rows["mail:crash"][0], rows["mail:reopen"][0]) == ("settled", "held")
    assert source_state(work, "reopen") == "open"


def test_what_another_clone_pushes_before_a_completion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    work, links, extra = meanwhile_workspace(tmp_path)
    stale = stale_clone(work, tmp_path)
    gaps = meanwhile_gaps(work, links, extra)

    def meanwhile(args: object, link: SourceLink, *rest: object) -> object:
        gaps[link.source.removeprefix("mail:")]()
        return complete_link(args, link, *rest)  # type: ignore[arg-type]

    monkeypatch.setattr(tadu.run_settle, "complete_link", meanwhile)
    # the run is on a clone that was never pulled, in name order of the link files
    assert main(settle_argv(stale, "--write", "--json")) == 1
    rows = settled_rows(capsys)
    codes = {source.removeprefix("mail:"): code for source, (code, _) in rows.items()}
    assert codes == {
        "added": "held",
        "released": "held",
        "deleted": "held",
        "again": "held",
        "second": "held",
        "reopened": "waiting",
        "branch": "waiting",
        "other": "completed",
        "named": "held",
        "unread": "held",
        "source-links/x.json": "invalid",
        "source-links/y.json": "invalid",
        "source-links/z.json": "invalid",
    }
    assert "second-2.json, second.json" in rows["mail:second"][1]
    completed = [name for name in links if source_state(work, name) == "completed"]
    assert completed == ["other"]


def test_what_is_pushed_while_the_provider_is_asked_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    work, links, extra = meanwhile_workspace(tmp_path)
    gaps = meanwhile_gaps(work, links, extra)

    def during(found: tuple[SourceLink, ...], *rest: object) -> object:
        rows = evaluate_links(found, *rest)  # type: ignore[arg-type]
        name = found[0].source.removeprefix("mail:")
        # a task reopened or a branch changed this late is the window the spec accepts
        if name not in ("reopened", "branch"):
            gaps[name]()
        return rows

    monkeypatch.setattr(tadu.complete_link, "evaluate_links", during)
    assert main(settle_argv(work, "--write", "--json")) == 1
    codes = {s.removeprefix("mail:"): code for s, (code, _) in settled_rows(capsys).items()}
    for name in ("added", "released", "deleted", "again", "second", "named", "unread"):
        assert (name, codes[name]) == (name, "held")
    asked = [r["id"] for r in provider_requests(work) if r["operation"] == "complete"]
    assert asked == ["branch", "other", "reopened"]


def test_a_clone_never_pulled_sees_the_new_link_and_the_new_default_branch(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = settle_workspace(tmp_path)
    stale = stale_clone(work, tmp_path)
    assert main(settle_argv(stale, "--json")) == 1
    assert settled_rows(capsys)["mail:a"][0] == "due"
    shop = work.repositories["shop"]
    (linked,) = work.links()[0].tasks
    git(shop, "switch", "-q", "-c", "trunk")
    name = f"{linked.task}.json"
    opened = json.dumps(settle_task(1, state="pending")[0])
    commit(shop, {f".tadu/closed/{name}": "", f".tadu/open/{name}": opened}, "Reopen")
    git(shop, "push", "-q", "origin", "trunk")
    bare = Path(git(shop, "remote", "get-url", "origin").strip())
    git(bare, "symbolic-ref", "HEAD", "refs/heads/trunk")
    assert main(settle_argv(stale, "--write", "--json")) == 0
    assert settled_rows(capsys)["mail:a"][0] == "waiting"
    git(bare, "symbolic-ref", "HEAD", "refs/heads/main")
    task, more = settle_task(2, state="pending")
    git(shop, "switch", "-q", "main")
    work.push_task("shop", task)
    push_link(work, "a", "mail:a", linked, more)
    assert main(settle_argv(stale, "--write", "--json")) == 0
    assert settled_rows(capsys)["mail:a"][0] == "waiting"
    assert source_state(work) == "open"
