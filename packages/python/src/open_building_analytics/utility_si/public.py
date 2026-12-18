"""Named SQL-profile transport, not a native Python arithmetic implementation."""

from .errors import UtilitySIError

SOURCES = {"openfdd.util-interval": "UTIL-INTERVAL", "openfdd.util-monthly": "UTIL-MONTHLY"}


def evaluate_utility_si(
    rule_id, connection_factory, scope, equipment_kind, bindings, relations, parameters=None
):
    if type(rule_id) is not str or rule_id not in SOURCES:
        raise UtilitySIError("not_implemented", "/ruleId", "Unknown utility SI rule")
    from .api import evaluate

    return evaluate(
        SOURCES[rule_id], connection_factory, scope, equipment_kind, bindings, relations, parameters
    )
