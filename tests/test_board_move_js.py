"""The page offers to move a task only where the server would take it."""

import json

from board_js import board_js, js_card, js_tools

REPOSITORIES = [{"key": key} for key in ("api", "shop", "blog", "old", "ro")]
PAYLOAD = {
    "writable": ["api", "shop", "blog", "old"],
    "formats": {"api": 2, "shop": 2, "blog": 2, "old": 1, "ro": 2},
    "tools": js_tools("write"),
    "workspace": {"repositories": REPOSITORIES},
}


def test_where_a_task_can_move() -> None:
    shown = board_js(f"""
    const {{ moveDestinations }} = await load("move-destinations.js");
    const payload = {json.dumps(PAYLOAD)};
    out([
      moveDestinations(payload, "api"),
      moveDestinations({{ ...payload, user: {{ login: "ana" }} }}, "api"),
      moveDestinations(null, "api"),
    ]);
    """)
    assert shown == [["shop", "blog"], [], []]


def test_the_move_form() -> None:
    task = js_card("backlog", key="t-1", path=".tadu/open/t-1.json", repository="api")
    item = js_card("backlog", key="k1", repository="api")
    shown = board_js(f"""
    const {{ cardActions }} = await load("card-actions.js");
    const {{ changeArguments }} = await load("change-arguments.js");
    const tools = {json.dumps(PAYLOAD["tools"])};
    const offered = (card, to) => cardActions(card, null, tools, to).find((a) => a.key === "move");
    const move = offered({json.dumps(task)}, ["shop", "blog"]);
    const [to] = move.spec.fields;
    out({{
      none: [offered({json.dumps(task)}, []), offered({json.dumps(item)}, ["shop"])].map((a) => a ?? null),
      to: [to.input, to.choices, to.required, to.value, to.plain],
      fields: move.spec.fields.map((f) => f.name),
      call: [move.spec.operation, changeArguments(move.spec, {{ to: "shop", label: "" }})],
    }});
    """)
    assert shown == {
        "none": [None, None],
        "to": ["select", ["shop", "blog"], True, "shop", True],
        "fields": ["to", "category", "type", "milestone", "label"],
        "call": ["move", {"ids": ["t-1"], "repository": "api", "to": "shop"}],
    }
