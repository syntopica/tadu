from pathlib import Path

from tadu.fact_collection import FactCollection
from tadu.fact_predicate import FactPredicate


def sample_fact_collection() -> FactCollection:
    path = Path("facts/tadu-facts.json")
    predicates = {
        "letter-received": FactPredicate("date", (), None),
        "rent": FactPredicate("money", (), 30),
        "status": FactPredicate("enum", ("open", "shut"), None),
    }
    return FactCollection(
        path.parent, path, 2, "n", {"housing": "Housing"}, predicates, 14, {}, (), ()
    )
