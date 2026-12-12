from tadu.fact_predicate import FactPredicate


def test_predicate_fields() -> None:
    assert FactPredicate("enum", ("a",), 3) == FactPredicate("enum", ("a",), 3)
