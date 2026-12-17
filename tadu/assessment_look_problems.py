"""Check what an assessment says its model did."""

from __future__ import annotations

_LOOKS = ("supports", "opened", "recomputed", "searched")


def assessment_look_problems(record: dict[str, object]) -> tuple[str, ...]:
    """Problems of `did` and `looked_at`, which only a model that could not judge may leave out."""
    did = record.get("did")
    done = [str(d) for d in did] if isinstance(did, list) else []
    out = []
    if not done:
        if "did" not in record and record.get("verdict") != "unable":
            out.append("did: required unless the verdict is unable")
        return tuple(out)
    if done != ["text"] and not set(done) <= set(_LOOKS):
        out.append(f'did: must be ["text"] alone, or some of {", ".join(_LOOKS)}')
    if len(set(done)) != len(done):
        out.append("did: names something twice")
    if "supports" in done and str(record.get("of"))[:2] != "n-":
        out.append("did: only a finding rests on other records, so supports needs one")
    if done != ["text"] and record.get("verdict") != "unable" and not record.get("looked_at"):
        out.append("looked_at: required: name the documents, calculations and searches")
    return tuple(out)
