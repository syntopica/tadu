from tadu.provider_item import ProviderItem


def test_items_compare_by_value() -> None:
    assert ProviderItem("a", "open", "r", None, ()) == ProviderItem("a", "open", "r", None, ())
