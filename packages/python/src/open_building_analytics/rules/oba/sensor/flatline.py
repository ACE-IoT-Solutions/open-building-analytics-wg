"""Sensor range remains too small over a complete trailing window."""


def predicate(values, params):
    return values["rolling_range"] <= params["rangeTolerance"]
