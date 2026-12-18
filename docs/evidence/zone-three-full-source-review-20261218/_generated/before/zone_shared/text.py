"""Plain metadata str/repr ownership; numerical and timestamp coercions stay separate."""

from typing import Any, cast

from .integers import integer_text


def source_repr(value: Any, active: set[int] | None = None) -> str:
    """Keep Python quoting/order with owned integers inside plain list/dict metadata.

    Wire JSON is acyclic; the ordinary Python recursive-container markers are
    retained for private callers too. Unsupported host objects keep their own
    original repr behavior and gain no new public carrier acceptance.
    """
    if isinstance(value, int) and not isinstance(value, bool):
        return integer_text(value)
    if type(value) in (list, dict):
        active = set() if active is None else active
        identity = id(value)
        if identity in active:
            return "[...]" if type(value) is list else "{...}"
        active.add(identity)
        try:
            if type(value) is list:
                return "[" + ", ".join(source_repr(item, active) for item in value) + "]"
            return (
                "{"
                + ", ".join(
                    source_repr(key, active) + ": " + source_repr(item, active)
                    for key, item in cast(dict, value).items()
                )
                + "}"
            )
        finally:
            active.remove(identity)
    return repr(value)


def source_text(value: Any) -> str:
    """Use unquoted strings and Python scalar spelling; recurse only plain metadata."""
    if isinstance(value, int) and not isinstance(value, bool):
        return integer_text(value)
    if type(value) in (list, dict):
        return source_repr(value)
    return str(value)
