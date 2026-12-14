"""Faithful, batch-only PostgreSQL 17 Open-FDD source-profile target."""

from .api import evaluate, evaluate_with_diagnostics, list_rules
from .transport import ProfileError

__all__ = ["evaluate", "evaluate_with_diagnostics", "list_rules", "ProfileError"]
