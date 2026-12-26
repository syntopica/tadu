from card_samples import make_card

from tadu.similar_cards import similar_cards


def test_the_limit_counts_only_cards_alike_enough() -> None:
    rare = make_card("Zebra payment export for every carrier, page, label, refund and invoice")
    alike = make_card("Webhook retries")
    common = tuple(make_card(f"Webhook retries {word} page") for word in ("card", "map", "log"))
    cards = (rare, alike, *common)
    query = "webhook retries zebra"
    assert [card for _, card in similar_cards(cards, query, 1)] == [rare]
    assert [card for _, card in similar_cards(cards, query, 1, min_overlap=0.5)] == [alike]
