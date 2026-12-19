"""Open Building Analytics: educational reference rules in canonical SI units."""

__version__ = "0.1.0"

from .apar import APARError
from .apar import classify_context as classify_apar_context
from .apar import normalize_commands as normalize_apar_commands
from .aircx import evaluate_condition as evaluate_aircx
from .cards import describe, list_rules
from .unitary_fcu import UnitaryFCUError, evaluate_unitary_fcu
from .schedule_runtime import ScheduleRuntimeError, evaluate_schedule_runtime
from .reset_trim import ResetTrimError, evaluate_reset_trim
from .core.operating_state import classify_operating_state
from .engine import run
from .economizer_screening import EconomizerError
from .economizer_screening import evaluate_exact as evaluate_economizer
from .vpacc import VPACCError, evaluate_vpacc

__all__ = [
    "APARError",
    "UnitaryFCUError",
    "evaluate_unitary_fcu",
    "evaluate_unitary_szvav",
    "UnitarySZVAVError",
    "ScheduleRuntimeError",
    "evaluate_schedule_runtime",
    "ResetTrimError",
    "evaluate_reset_trim",
    "classify_apar_context",
    "normalize_apar_commands",
    "classify_operating_state",
    "evaluate_aircx",
    "EconomizerError",
    "evaluate_economizer",
    "VPACCError",
    "evaluate_vpacc",
    "describe",
    "list_rules",
    "run",
]

from .unitary_szvav import UnitarySZVAVError, evaluate_unitary_szvav

# Named PG-backed metric route; Python owns transport only.
from .utility_si.public import evaluate_utility_si as evaluate_utility_si

__all__.append("evaluate_utility_si")

# Named typed19 profile; this export does not activate global run().
from .zone_comfort import evaluate_zone_comfort as evaluate_zone_comfort
__all__.append("evaluate_zone_comfort")
