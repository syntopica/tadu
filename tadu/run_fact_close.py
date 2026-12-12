"""The fact refute and drop commands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_person_by import fact_person_by
from tadu.fact_target import fact_target
from tadu.fact_write_error import FactWriteError
from tadu.finished_fact_close import finished_fact_close
from tadu.print_fact_saved import print_fact_saved
from tadu.save_fact import save_fact

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection

_STATES = {"refute": "refuted", "drop": "dropped"}


def run_fact_close(args: argparse.Namespace, collection: FactCollection) -> int:
    """Close a claimed fact as refuted (it needs sources) or dropped, without a seal.

    `--by` is checked as a person; the format keeps no key for who closed a fact.
    """
    name = args.fact_command
    state = _STATES[name]
    fact_person_by(args.by)
    fact, previous, before = fact_target(collection, args.fact_id)
    done = finished_fact_close(collection, str(fact["id"]), state)
    if done is not None:
        path = save_fact(collection, done[0], previous=done[1], write=args.write)
        print_fact_saved(name, path, write=args.write)
        return 0
    if fact.get("state") != "claimed":
        msg = f"state: only a claimed fact can be closed, this one is {fact.get('state')}"
        raise FactWriteError((msg,))
    closed = {
        **fact,
        "state": state,
        "closed": args.today.isoformat(),
        "resolution": args.resolution.strip(),
    }
    path = save_fact(collection, closed, previous=previous, write=args.write, before=before)
    print_fact_saved(name, path, write=args.write)
    return 0
