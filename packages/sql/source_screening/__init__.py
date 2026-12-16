"""Fixed first-six PostgreSQL educational screening target; no global registration."""

from .api import evaluate, evaluate_with_diagnostics, list_rules
from .binding import ScreeningSQLError

__all__ = ["evaluate", "evaluate_with_diagnostics", "list_rules", "ScreeningSQLError"]
