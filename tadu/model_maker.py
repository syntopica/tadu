"""The maker of a model."""

from __future__ import annotations


def model_maker(assessment: dict[str, object]) -> str:
    """The part of `model` before the slash."""
    return str(assessment["model"]).partition("/")[0]
