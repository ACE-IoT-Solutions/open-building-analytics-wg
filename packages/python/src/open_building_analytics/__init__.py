"""Open Building Analytics: educational reference rules in canonical SI units."""

__version__ = "0.1.0"

from .apar import APARError
from .apar import classify_context as classify_apar_context
from .apar import normalize_commands as normalize_apar_commands
from .cards import describe, list_rules
from .core.operating_state import classify_operating_state
from .engine import run

__all__ = [
    "APARError",
    "classify_apar_context",
    "normalize_apar_commands",
    "classify_operating_state",
    "describe",
    "list_rules",
    "run",
]
