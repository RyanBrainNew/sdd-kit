"""Test helpers shipped with the SDD core.

The decorators in this module are no-ops at runtime. They exist so trace and
check can associate a test with one or more Spec acceptance criteria without
importing or executing the test module. The scanner reads the AST, so the
decorator only needs to be present in source form.
"""

from __future__ import annotations

from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def ac(*ids: str) -> Callable[[F], F]:
    """Mark a test as covering one or more acceptance criteria.

    ``@ac("AC-001-1")`` and ``@ac("AC-001-1", "AC-001-2")`` are both valid.
    Stacking the decorator also works. The function is returned unchanged
    except for an ``__sdd_acs__`` tuple used by in-process introspection.
    """

    def decorator(function: F) -> F:
        existing = tuple(getattr(function, "__sdd_acs__", ()))
        markers = tuple(dict.fromkeys((*existing, *ids)))
        try:
            function.__sdd_acs__ = markers  # type: ignore[attr-defined]
        except (AttributeError, TypeError):
            pass
        return function

    return decorator


sdd_ac = ac

__all__ = ["ac", "sdd_ac"]
