"""
Water-Side HVAC Equipment Fault Detection Rules.

This module contains fault detection rules for water-side equipment including:
- Cooling towers (fan failure, fill fouling)
- Chillers (condenser fouling, refrigerant leaks, flow issues)
- Boilers (short cycling, kettling)
- Pumps (cavitation, seal leaks, vibration)
- Heat exchangers (fouling)

Water-side faults create CASCADING FAILURES that manifest as hundreds of
air-side symptoms. These rules are critical for preventing alarm fatigue
through cross-system fault suppression.

Example Cascade:
    Cooling Tower Fan Failure →
    Chiller Inefficiency →
    20 AHUs Unable to Cool →
    200 VAVs Zone Temp Not Met →
    = 223 alarms from ONE root cause

With proper suppression: 1 actionable alarm identifying the cooling tower fan.
"""

from . import cooling_tower_fan_failure
from . import chiller_condenser_fouling
from . import pump_cavitation
from . import boiler_short_cycling

__all__ = [
    "cooling_tower_fan_failure",
    "chiller_condenser_fouling",
    "pump_cavitation",
    "boiler_short_cycling",
]
