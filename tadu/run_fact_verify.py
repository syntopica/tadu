"""The fact verify command."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_person_by import fact_person_by
from tadu.fact_seal import fact_seal
from tadu.fact_target import fact_target
from tadu.fact_write_error import FactWriteError
from tadu.finished_fact_close import finished_fact_close
from tadu.print_fact_saved import print_fact_saved
from tadu.save_fact import save_fact
from tadu.supersede_problems import supersede_problems
from tadu.verify_fact_sources import verify_fact_sources

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_fact_verify(args: argparse.Namespace, collection: FactCollection) -> int:
    """Verify a claimed fact: re-run its checks, seal it and move it to `closed/`."""
    by = fact_person_by(args.by)
    fact, previous, before = fact_target(collection, args.fact_id, split=True)
    done = finished_fact_close(collection, str(fact["id"]), "verified")
    if done is not None:
        path = save_fact(collection, done[0], previous=done[1], write=args.write, before=before)
        print_fact_saved("verify", path, write=args.write)
        return 0
    if fact.get("state") != "claimed":
        msg = f"state: only a claimed fact can be verified, this one is {fact.get('state')}"
        raise FactWriteError((msg,))
    problems = supersede_problems(build_fact_index((collection,)), fact)
    if problems:
        raise FactWriteError(problems)
    sources = verify_fact_sources(collection, fact)
    verified: dict[str, object] = {
        **fact,
        "state": "verified",
        "sources": sources,
        "verified": args.today.isoformat(),
        "verified_by": by,
    }
    # the seal covers what is written: the canonical text drops empty values
    verified["seal"] = fact_seal(json.loads(canonical_fact_text(verified)))
    path = save_fact(collection, verified, previous=previous, write=args.write, before=before)
    print_fact_saved("verify", path, write=args.write)
    return 0
