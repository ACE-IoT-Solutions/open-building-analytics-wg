"""
Variable Air Volume (VAV) terminal unit fault detection rules.

This module contains fault detection rules for VAV boxes including:
- Stuck damper
- Damper hunting/unstable control
- Leaking reheat valve
- Failed airflow sensor (reads zero)
- Zone temperature sensor bias
"""

from . import stuck_damper
from . import damper_hunting
from . import leaking_reheat_valve
from . import failed_airflow_sensor
from . import zone_temp_sensor_bias

__all__ = [
    "stuck_damper",
    "damper_hunting",
    "leaking_reheat_valve",
    "failed_airflow_sensor",
    "zone_temp_sensor_bias",
]
