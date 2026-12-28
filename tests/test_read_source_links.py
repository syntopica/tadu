from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from remote_repo import remote_repo

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.linked_task import LinkedTask
from tadu.read_source_links import read_source_links
from tadu.remote_tip import RemoteTip
from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text

TASK = "t-22222222-2222-4222-8222-222222222222"
MARKED = LinkedTask("shop", TASK, "urn:uuid:11111111-1111-4111-8111-111111111111")


def link(name: str) -> SourceLink:
    return SourceLink(name, f"mail:{name}", "r1", (MARKED,), None)


INVALID = {
    "broken.json": "not strict JSON",
    "bytes.json": "not UTF-8",
    "deep.json": "nested deeper than 200 levels",
    "linked.json": "not a regular file",
    "notes.md": "not a .json file",
    "old": "not a regular file",
    "z.json": "name is not plain",
}


@pytest.fixture(scope="module")
def tip(tmp_path_factory: pytest.TempPathFactory) -> RemoteTip:
    root = git_repo(tmp_path_factory.mktemp("links"))
    folder = root / "team" / "source-links"
    folder.mkdir(parents=True)
    (folder / "bytes.json").write_bytes(b"\xff")
    (folder / "linked.json").symlink_to("b.json")
    files = {"b.json": source_link_text(link("b.json")), "a.json": source_link_text(link("a.json"))}
    files |= {
        "broken.json": "{",
        "deep.json": "[" * 201 + "]" * 201,
        "notes.md": "x",
        "old/c.json": "{}",
    }
    named = {f"team/source-links/{name}": text for name, text in files.items()}
    commit(root, named | {"flat/source-links": "x"}, "Links")
    # Shown without the control character. Only in the index: Windows allows no such file.
    blob = git(root, "hash-object", "-w", "flat/source-links").strip()
    entry = f"100644,{blob},team/source-links/z\x01.json"
    anywhere = ("-c", "core.protectNTFS=false")
    git(root, *anywhere, "update-index", "--add", "--cacheinfo", entry)
    git(root, *anywhere, "commit", "-q", "-m", "Control character")
    return RemoteTip(root, "main", git(root, "rev-parse", "HEAD").strip(), "team/")


def test_one_invalid_link_hides_no_valid_one(tip: RemoteTip) -> None:
    valid, invalid = read_source_links(tip)
    assert valid == (link("a.json"), link("b.json"))
    assert [name for name, _ in invalid] == list(INVALID)
    assert all(name.isprintable() and why.isprintable() for name, why in invalid)


@pytest.mark.parametrize("name", INVALID)
def test_why_it_is_invalid(tip: RemoteTip, name: str) -> None:
    assert INVALID[name] in dict(read_source_links(tip)[1])[name]


def test_no_folder_means_no_links(tip: RemoteTip) -> None:
    assert read_source_links(RemoteTip(tip.root, "main", tip.commit, "")) == ((), ())


def test_a_file_where_the_folder_belongs(tip: RemoteTip) -> None:
    flat = RemoteTip(tip.root, "main", tip.commit, "flat/")
    assert read_source_links(flat) == ((), (("source-links", "not a folder"),))


def test_only_the_remote_copy_counts(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    git(tmp_path, "clone", "-q", str(bare), "other")
    commit(tmp_path / "other", {"source-links/a.json": source_link_text(link("a.json"))}, "Link")
    git(tmp_path / "other", "push", "-q", "origin", "main")
    (clone / "source-links").mkdir()
    (clone / "source-links" / "b.json").write_text(source_link_text(link("b.json")))
    assert read_source_links(fetch_remote_tip(clone)) == ((link("a.json"),), ())
