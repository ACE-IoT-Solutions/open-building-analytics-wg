"""Three-valued equipment run proof."""

import math
from typing import Any


def finite(value: Any) -> float | None:
    """Normalize missing and non-finite numerical inputs."""
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def run_proof(status: float | None) -> bool | None:
    """The slice requires a fan status; unknown is distinct from off."""
    return None if status is None else status > 0.05
