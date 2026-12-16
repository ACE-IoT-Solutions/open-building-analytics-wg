"""Hand input descriptors and explicit seconds; no detector, renderer or SQL import."""

from typing import Any

BASE = {
    "mixed_air_temperature": 19,
    "return_air_temperature": 20,
    "outdoor_air_intake_temperature": 0,
    "outdoor_air_intake_minimum": None,
    "supply_fan_operating_status": 1,
    "supply_fan_command": None,
    "operating_status": 1,
}


def case(
    id,
    kind,
    fs,
    note,
    *,
    cs=1800,
    active=1800,
    n=7,
    poll=300,
    params=None,
    values=None,
    series=None,
    offsets=None,
    skip=False,
    omit=None,
    empty=False,
) -> dict[str, Any]:
    """fs/cs/active are author-declared seconds, never evaluated source predicates."""
    return dict(
        id=id,
        kind=kind,
        hand=dict(faultSeconds=fs, coveredSeconds=cs, activeSeconds=active, skip=skip, note=note),
        n=n,
        pollSeconds=poll,
        params=params or {},
        values=values or {},
        series=series or {},
        offsets=offsets,
        omit=omit or [],
        empty=empty,
    )
