"""Whether a regular expression repeats a group that can match one text in several ways."""

from __future__ import annotations

from re import _parser as parser  # type: ignore[attr-defined]

from tadu.nested_quantifier_scan import NestedQuantifierScan


def has_nested_quantifier(pattern: str) -> bool:
    """True when a repeat that can run more than once holds another repeat, as in `(a+)+$`.

    Python's `re` backtracks without a time limit and such a pattern takes exponential time on a
    line that almost matches. A possessive repeat (`a++`) or an atomic group (`(?>a+)`) cannot be
    backtracked into, so a repeat inside one is not nested in the repeat around it. Alternatives
    that can start alike, as in `(a|aa)+`, count as a repeat. `re.error` when the pattern does not compile.
    """
    return NestedQuantifierScan().found_in(parser.parse(pattern))
