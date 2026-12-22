from dataclasses import replace
from pathlib import Path
from typing import override

from fake_provider import fake_provider
from sample_link import LINK

from tadu.evaluate_links import evaluate_links
from tadu.linked_task import LinkedTask
from tadu.provider import Provider
from tadu.remote_reader import RemoteReader
from tadu.remote_task import RemoteTask


class DoneReader(RemoteReader):
    def __init__(self) -> None:
        pass

    @override
    def task(self, linked: LinkedTask) -> RemoteTask:
        return RemoteTask("done", None)


def test_one_row_for_each_source_still_followed(tmp_path: Path) -> None:
    items = {i: {"state": "open", "revision": "r1"} for i in ("a", "e")}
    provider = Provider("mail", tuple(fake_provider(tmp_path, items)), ())
    links = (
        LINK,
        replace(LINK, name="old.json", source="mail:b", released="2026-11-01"),
        replace(LINK, name="c1.json", source="mail:c"),
        replace(LINK, name="c2.json", source="mail:c"),
        replace(LINK, name="d.json", source="gone:d"),
        replace(LINK, name="e.json", source="mail:e"),
    )
    found = evaluate_links(links, {"mail": provider}, DoneReader(), {"x": "mail:e"})
    rows = {source: (row.code, row.person) for source, _, row in found}
    assert rows == {
        "mail:a": ("due", True),
        "mail:c": ("invalid", True),
        "gone:d": ("provider_failed", True),
        "mail:e": ("held", True),
    }
    said = {source: row.detail for source, _, row in found}
    assert "c1.json, c2.json" in said["mail:c"]
    assert "delete the others from source-links/, push" in said["mail:c"]
    assert "no provider gone" in said["gone:d"]
    assert [len(tasks) for source, tasks, _ in found if source == "mail:c"] == [2]
    # one question for all the ids, none about a released or doubled link
    (request,) = (tmp_path / "requests.jsonl").read_text().splitlines()
    assert '"ids": ["a", "e"]' in request
