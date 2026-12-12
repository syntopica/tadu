from tadu.fact_tools import FACT_TOOLS
from tadu.operation_tools import operation_tools


def test_two_read_only_tools_outside_the_registry() -> None:
    assert list(FACT_TOOLS) == ["fact_list", "fact_show"]
    for name, tool in FACT_TOOLS.items():
        assert tool["name"] == name
        assert tool["annotations"]["readOnlyHint"] is True  # type: ignore[index]
        assert name not in operation_tools("admin")
