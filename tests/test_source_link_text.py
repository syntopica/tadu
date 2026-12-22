from tadu.linked_task import LinkedTask
from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text

LINKED = LinkedTask("shop", "t-1", "urn:uuid:2")


def test_the_file_of_the_spec() -> None:
    link = SourceLink("0b6f.json", "mail:\u00f1", "r1", (LINKED,), None)
    assert source_link_text(link) == (
        '{\n  "version": 1,\n  "source": "mail:\u00f1",\n  "revision": "r1",\n'
        '  "tasks": [\n    {\n      "repository": "shop",\n      "task": "t-1",\n'
        '      "mark": "urn:uuid:2"\n    }\n  ]\n}\n'
    )


def test_a_released_link_carries_its_date_last() -> None:
    link = SourceLink("0b6f.json", "mail:a", "r1", (LINKED,), "2026-12-22")
    assert source_link_text(link).endswith('  ],\n  "released": "2026-12-22"\n}\n')
