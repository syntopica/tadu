"""The counts `tadu next` prints agree with what `inbox` lists."""

from collections import Counter
from datetime import date

import pytest
from card_samples import make_card

from tadu.card import Card
from tadu.inbox_cards import inbox_cards
from tadu.next_cards import next_cards
from tadu.next_summary import next_summary

TODAY = date(2026, 11, 16)
AHEAD = date(2026, 11, 17)
INBOX = "(`tadu inbox` lists what waits on a person now)"
LIST = "(`tadu list --open` lists them)"


def summary(*cards: Card, person: str | None = None) -> str:
    return next_summary(cards, next_cards(cards, person, TODAY), person, TODAY)


@pytest.mark.parametrize(
    ("card", "words", "where"),
    [
        (make_card("a", kind="decision"), "to decide", INBOX),
        (make_card("a", kind="decision", check_on=TODAY), "to decide", INBOX),
        (make_card("a", kind="later"), "kept for later", LIST),
        (make_card("a", kind="later", check_on=AHEAD), "kept for later", LIST),
        (make_card("a", kind="later", check_on=TODAY), "to check", INBOX),
        (make_card("a", kind="later", check_on=AHEAD, due=TODAY), "to check", INBOX),
        (make_card("a", kind="waiting"), "waiting with no follow-up due", LIST),
        (make_card("a", kind="waiting", due=TODAY), "to chase", INBOX),
        (make_card("a", "!", due=TODAY), "blocked", LIST),
        (make_card("a", "!", check_on=TODAY), "blocked with a check due", INBOX),
        (
            make_card("a", kind="later", check_on=TODAY, not_before=AHEAD),
            "deferred to a later day",
            LIST,
        ),
        (make_card("a", kind="later", assignees=("bo",)), "assigned to others", LIST),
    ],
)
def test_each_item_is_counted_once_and_the_pointer_holds_it(
    card: Card, words: str, where: str
) -> None:
    text = summary(card, person="ana")
    assert text.startswith(f"nothing an agent can do alone; not for an agent alone: 1 {words}")
    assert text.endswith(where)
    assert text.count("1 ") == 1


def test_counts_come_in_a_fixed_order_and_a_listed_task_is_not_counted() -> None:
    cards = (
        make_card("later", kind="later"),
        make_card("blocked", "!"),
        make_card("pick", kind="decision"),
        make_card("work"),
    )
    assert summary(*cards) == (
        f"not for an agent alone: 1 to decide, 1 blocked, 1 kept for later {INBOX}"
    )


def test_nothing_left_out_says_nothing() -> None:
    assert summary(make_card("work")) == ""
    assert summary() == "nothing an agent can do alone"


def test_the_counts_are_those_of_the_inbox() -> None:
    cards = tuple(
        make_card(f"{kind} {state} {day}", state, kind=kind, check_on=day)
        for kind in ("decision", "waiting", "later", "task", None)
        for state in " ~!"
        for day in (None, TODAY, AHEAD)
    )
    listed = Counter(section for section, _ in inbox_cards(cards, None, TODAY))
    chosen_due = sum(c.item.fields.check_on == TODAY for c in next_cards(cards, None, TODAY))
    text = summary(*cards)
    assert f"{listed['decide']} to decide, {listed['chase']} to chase" in text
    assert listed["check"] == 3 + 2 + chosen_due
    assert "3 to check, 4 blocked, 2 blocked with a check due" in text
