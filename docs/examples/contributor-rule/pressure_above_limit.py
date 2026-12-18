"""Unregistered tutorial predicate; 500Pa is an authored example, not a site setting."""


def predicate(values, params):
    return values["discharge_air_static_pressure"] > params["limit"]
