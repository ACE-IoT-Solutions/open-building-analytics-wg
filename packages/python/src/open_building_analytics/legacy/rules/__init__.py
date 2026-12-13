"""
Analytics rule modules for building fault detection.

This package contains implementations of fault detection rules for various
building equipment types, following the standard interface defined by the
Open Building Analytics Working Group.
"""

from .historical import (
    ahu_leaking_cooling_valve as ahu_leaking_cooling_valve,
    ahu_sensor_bias as ahu_sensor_bias,
    ahu_stuck_oa_damper as ahu_stuck_oa_damper,
    vav_leaking_reheat_valve as vav_leaking_reheat_valve,
)
