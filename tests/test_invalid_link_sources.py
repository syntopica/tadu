from pathlib import Path

from git_repo import commit, git, git_repo
from sample_link import LINK

from tadu.invalid_link_sources import invalid_link_sources
from tadu.remote_tip import RemoteTip
from tadu.source_link_text import source_link_text

FILES = {
    "good.json": source_link_text(LINK),
    "no-tasks.json": '{"version": 1, "source": "mail:b", "revision": "r1", "tasks": []}',
    "merge.json": '<<<<<<< HEAD\n{"source": "mail:c"}\n',
    "twice.json": '{"source": "mail:d", "source": "mail:e"}',
    "list.json": "[]",
    "not-a-source.json": '{"source": "MAIL"}',
    "deep.json": "[" * 100_000,
    "sub/a.json": "{}",
}


def test_the_source_of_each_invalid_entry_when_it_can_be_read(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    sha = commit(root, {f"source-links/{name}": text for name, text in FILES.items()}, "Links")
    found = invalid_link_sources(RemoteTip(root, "main", sha, ""))
    names = {entry.partition("source-links/")[2]: source for entry, source in found.items()}
    assert names == dict.fromkeys(set(FILES) - {"good.json", "sub/a.json"} | {"sub"}) | {
        "no-tasks.json": "mail:b"
    }
    empty = commit(root, {f"source-links/{name}": "" for name in FILES}, "None")
    assert invalid_link_sources(RemoteTip(root, "main", empty, "")) == {}


def test_a_changed_file_is_another_entry(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    first = commit(root, {"source-links/x.json": "{"}, "One")
    second = commit(root, {"source-links/x.json": "["}, "Two")
    tips = [RemoteTip(root, "main", sha, "") for sha in (first, second)]
    assert set(invalid_link_sources(tips[0])) != set(invalid_link_sources(tips[1]))


def test_a_submodule_has_no_source_git_can_read(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    commit(root, {"README.md": "x"}, "One")
    git(root, "update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},source-links/a.json")
    git(root, "commit", "-q", "-m", "Submodule")
    tip = RemoteTip(root, "main", git(root, "rev-parse", "HEAD").strip(), "")
    assert list(invalid_link_sources(tip).values()) == [None]
