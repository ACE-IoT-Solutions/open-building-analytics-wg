"""Excessive operating-state transitions in a trailing hour."""


def predicate(values, params):
    return values["transition_count"] > params["maxTransitions"]
