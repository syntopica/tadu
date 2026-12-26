from dataclasses import replace
from datetime import date

from card_samples import make_card

from tadu.hold_reasons import hold_reasons


def test_a_blocker_of_another_repository_with_the_same_key_holds_nothing() -> None:
    card = make_card("Pay")
    extras = replace(card.item.extras, relations=(("blocked_by", "Fix"),))
    waits = replace(card, item=replace(card.item, extras=extras))
    fix = make_card("Fix")
    today = date(2026, 11, 4)
    assert hold_reasons((waits, replace(fix, repository="blog")), today) == {}
    assert hold_reasons((waits, fix), today) == {id(waits): "blocker"}
