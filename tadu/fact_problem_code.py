"""The doctor code of one fact problem."""

from __future__ import annotations

_DECLARED = ("topic: not declared", "predicate: not declared", "value: must be of type")


def fact_problem_code(problem: str) -> str:
    """V021 for a tripwire, V017 for a bare null, V005 for a declaration or type, else V001."""
    if problem.startswith("tripwires["):
        return "V021"
    if problem.startswith("value: null needs"):
        return "V017"
    if problem.startswith(_DECLARED):
        return "V005"
    return "V001"
