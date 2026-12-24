import pytest

from tadu.appended_rule_block import appended_rule_block
from tadu.rule_block_text import rule_block_text


@pytest.mark.parametrize(
    ("text", "fits"),
    [
        ("", True),
        ("# Rules\n", True),
        ("```\nmake\n```\n", True),
        ("```bash\nmake\n", False),
        ("~~~~\nmake\n~~~\n", False),
    ],
    ids=["empty", "text", "closed", "open", "too short a close"],
)
def test_the_block_goes_after_the_text_unless_a_fence_is_open(text: str, *, fits: bool) -> None:
    block = rule_block_text()
    separator = "\n" if text else ""
    expected = text + separator + block if fits else None
    assert appended_rule_block(text, block, "\n") == expected
