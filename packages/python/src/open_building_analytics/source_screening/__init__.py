"""Fixed six-screen implementation; public exact entry point checks native availability."""

from .engine import evaluate_candidate as evaluate_candidate
from .contracts import ScreeningError
from .public import evaluate_exact

__all__ = ["ScreeningError", "evaluate_exact"]
