"""tadu migrate copies a fenced code block of an item into its notes, line by line."""

import pytest

from tadu.read_v1_continuation import read_v1_continuation
from tadu.split_blocker import split_blocker
from tadu.v1_task import v1_task

ID = "t-3f2a1b4c-5d6e-4f70-8a91-b2c3d4e5f607"
NAMES = (
    *("ID", "Priority", "Assignees", "Due", "Labels", "Queue", "Kind", "Check on", "Not before"),
    *("Estimate", "Depends on", "Done when"),
)


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("fence", ["```", "~~~~"])
def test_a_field_in_a_code_block_is_text(name: str, fence: str) -> None:
    code = [f"{fence}yaml", "a: 1", "", "", f"{name}: {ID}", "", "\tcmd", fence]
    parts = read_v1_continuation(("", *(f"  {line}" for line in code), "", "  Labels: real"))
    assert parts.notes == code
    assert parts.fields == {"Labels": "real"}
    assert (parts.blocked_by, parts.done_when) == ([], [])


@pytest.mark.parametrize("name", ["Result", "Evidence", "Resolution", "Files"])
def test_a_log_bullet_in_a_code_block_is_text(name: str) -> None:
    code = ["```", f"- {name}: a, b", "    deeper", "```"]
    lines = ("  - Evidence: real", *(f"  {line}" for line in code), "  - Files: real.py")
    parts = read_v1_continuation(lines)
    assert parts.notes == code
    assert parts.bullets == {"Evidence": ["real"], "Files": ["real.py"]}


def test_a_line_of_a_block_outside_the_indent_keeps_its_tab() -> None:
    parts = read_v1_continuation(("", "  ```make", "\tcc main.c", "   ", "  ```"))
    assert parts.notes == ["```make", "\tcc main.c", "", "```"]


def test_an_id_in_a_code_block_under_depends_on_blocks_nothing() -> None:
    other = ID.replace("3f2a", "4f2a")
    code = ["```", other, "```"]
    lines = ("", f"  Depends on: {ID}", *(f"  {line}" for line in code))
    parts = read_v1_continuation(lines)
    assert parts.blocked_by == [ID]
    assert parts.notes == [f"Depends on: {ID}", *code]


def test_a_code_block_is_not_the_blocker() -> None:
    code = ["```", "make", "", "make test", "```"]
    assert split_blocker(["Waiting for", "Ana.", *code]) == ("Waiting for Ana.", "", code)
    assert split_blocker([*code, "", "Waiting.", "", "More."]) == (
        *("Waiting.", ""),
        [*code, "", "More."],
    )
    assert split_blocker([*code, "", "Waiting."]) == ("Waiting.", "", code)
    assert split_blocker(code) == ("", "", code)


def test_the_task_holds_the_block_and_its_own_values() -> None:
    code = ["```", "- Files: a,b", "", "Priority: high", "```"]
    block = ("- [ ] Ship it", "", *(f"  {line}" for line in code), "", "  Priority: low")
    task = v1_task(block, None, "TODO.md:0")[0]
    assert (task["priority"], task["files"], task["notes"]) == ("low", [], code)
