import pytest

from tadu.fact_tool_argv import fact_tool_argv


def test_fact_list_builds_flags_and_values_explicitly() -> None:
    args = {"current": True, "stale": False, "topic": "housing", "subject": "-x"}
    assert fact_tool_argv("fact_list", args, "/top") == [
        "fact",
        "--no-config",
        "list",
        "--dir=/top",
        "--current",
        "--topic=housing",
        "--subject=-x",
    ]
    assert fact_tool_argv("fact_list", {}, "/top")[:4] == [
        "fact",
        "--no-config",
        "list",
        "--dir=/top",
    ]


def test_fact_show_takes_its_id() -> None:
    assert fact_tool_argv("fact_show", {"id": "f-1234"}, "/top") == [
        "fact",
        "--no-config",
        "show",
        "--dir=/top",
        "f-1234",
    ]


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("fact_list", []),
        ("fact_list", {"json": True}),
        ("fact_list", {"current": "yes"}),
        ("fact_list", {"topic": 3}),
        ("fact_show", {}),
        ("fact_show", {"id": " "}),
        ("fact_show", {"id": 4}),
        ("fact_show", {"id": "f-1", "extra": 1}),
        ("fact_show", {"id": "--dir=x"}),
    ],
)
def test_wrong_arguments_give_a_sentence(name: str, arguments: object) -> None:
    assert isinstance(fact_tool_argv(name, arguments, "/top"), str)
