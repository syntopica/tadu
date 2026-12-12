import json
from dataclasses import replace
from pathlib import Path

from fact_collection_at import fact_collection_at
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B, C

from tadu.fact_normal_form import fact_normal_form
from tadu.fact_predicate import FactPredicate
from tadu.predicate_type_findings import predicate_type_findings
from tadu.verified_version import VerifiedVersion


def test_one_finding_per_retyped_predicate_and_none_for_the_rest(tmp_path: Path) -> None:
    root = git_repo(tmp_path)
    sha = commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST)}, "manifest")
    collection = fact_collection_at(root)
    now = replace(collection, predicates={"letter-received": FactPredicate("text", (), None)})
    forms: dict[str, dict[str, object]] = {
        A: {"predicate": "letter-received"},
        B: {"predicate": "letter-received"},
        C: {"predicate": "gone"},
        "x": {"predicate": 1},
    }
    first = {i: VerifiedVersion(i, sha, fact_normal_form(f)) for i, f in forms.items()}
    found = predicate_type_findings(root, now, first)
    assert [(f.code, f.severity) for f in found] == [("K003", "error")]
    assert predicate_type_findings(root, collection, first) == ()
