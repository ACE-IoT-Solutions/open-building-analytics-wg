"""OA-1 exact source aggregates; metadata unavailable until separate qualification."""

from .errors import MinimumOaError
from .public import evaluate_exact, preflight

__all__ = ["MinimumOaError", "evaluate_exact", "preflight"]
