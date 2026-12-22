from pathlib import Path

from fake_provider import fake_provider

from tadu.provider import Provider
from tadu.provider_item import ProviderItem
from tadu.source_items import source_items


def test_each_source_has_its_item_or_a_reason(tmp_path: Path) -> None:
    command = fake_provider(tmp_path, {"a:1": {"state": "open", "revision": "r1"}})
    providers = {"mail": Provider("mail", tuple(command), ())}
    found = source_items(("mail:a:1", "gone:b"), providers)
    assert found == {
        "mail:a:1": ProviderItem("a:1", "open", "r1", None, ()),
        "gone:b": "no provider gone in [providers] of your config.toml",
    }
    assert source_items((), providers) == {}
