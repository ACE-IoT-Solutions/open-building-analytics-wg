"""Aggregate static canonical configuration errors before caller frame access."""

from typing import Any, cast

import math
from numbers import Real
from . import binding, parameters
from .catalog import RULES
from .errors import AdmissionError


def resolve(rule_id, roles, by_rule, weather_roles, weather_present, poll, flags):
    issues = []
    bound = resolved = None
    try:
        bound = binding.validate(roles)
        for role in RULES[rule_id]["required"]:
            if role not in bound:
                issues.append("/binding/" + role)
    except AdmissionError as error:
        issues.append(error.path)
    try:
        resolved = parameters.resolve(rule_id, by_rule)
    except AdmissionError as error:
        issues.append(error.path)
    if weather_roles is not None:
        try:
            binding.validate(weather_roles)
        except AdmissionError as error:
            issues.append("/weatherBinding" + error.path.removeprefix("/binding"))
    elif weather_present:
        issues.append("/weatherBinding")
    try:
        if isinstance(poll, bool) or not isinstance(poll, Real):
            issues.append("/configuration/pollSeconds")
        else:
            poll = float(poll)
            if not math.isfinite(poll):
                issues.append("/configuration/pollSeconds")
    except (TypeError, ValueError, OverflowError):
        issues.append("/configuration/pollSeconds")
    for name, value in flags.items():
        if type(value) is not bool:
            issues.append("/configuration/" + name)
    if issues:
        raise AdmissionError("invalid_configuration", min(issues))
    cast(Any, resolved)["require_operational_gates"] = (
        cast(Any, resolved)["require_operational_gates"] and flags["require_operational_gates"]
    )
    return bound, resolved, poll
