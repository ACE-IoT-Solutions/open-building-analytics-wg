"""Distinct named SI aggregate route; never a Source renderer-host alias."""

from .gate import preflight


def evaluate(
    rule_id, connection_factory, scope, equipment_kind, bindings, relations, parameters=None
):
    resources = preflight(rule_id)
    from .boundary import prepare

    prepared = prepare(rule_id, scope, equipment_kind, bindings, relations, parameters)
    from .engine import run_prepared

    with connection_factory() as connection:
        return run_prepared(connection, resources, prepared)
