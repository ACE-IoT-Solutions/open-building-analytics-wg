"""Unlinked single-scope SI boundary. Python performs no evaluation arithmetic.

Policy A is prospective: no row filtering or grouping is hidden in scope checks.
Caller role columns are mapped to fixed SQL columns, preserving every row/value.
"""

from .errors import UtilitySIError


def reject(path, message):
    raise UtilitySIError("invalid_input", path, message)


def prepare(rule_id, scope, equipment_kind, bindings, relations, parameters=None):
    if rule_id not in ("UTIL-INTERVAL", "UTIL-MONTHLY"):
        reject("/ruleId", "Unknown utility rule")
    if type(scope) is not str or not scope:
        reject("/equipmentId", "Expected an explicit nonempty scope identity")
    if equipment_kind not in ("meter", "ahu", "heatpump"):
        reject("/equipmentKind", "Equipment kind is outside this proposed profile")
    if type(bindings) is not dict:
        reject("/bindings", "Expected a role binding object")
    units = {"electric_energy": "J", "electric_power": "W"}
    for role, binding in bindings.items():
        if role not in units or type(binding) is not dict:
            reject("/bindings", "Unknown or malformed role binding")
        if set(binding) != {"column", "unit"} or type(binding["column"]) is not str:
            reject("/bindings", "Expected a column and canonical SI unit")
        if binding["unit"] != units[role]:
            reject("/bindings", "Role unit does not match its canonical SI quantity")
    # No all-roles/any-role requirement: both are optional in original source.
    values = {} if parameters is None else parameters
    key = "maeJ" if rule_id == "UTIL-INTERVAL" else "deviationPercent"
    default, lower, upper = (
        (18000000.0, 1800000.0, 360000000.0) if key == "maeJ" else (10.0, 2.0, 50.0)
    )
    if type(values) is not dict or set(values) - {key}:
        reject("/parameters", "Unknown utility parameter")
    threshold = values.get(key, default)
    if type(threshold) not in (int, float) or not lower <= threshold <= upper:
        reject("/parameters/" + key, "Utility threshold is outside its declared range")
    if type(relations) is not dict:
        reject("/relations", "Expected named relations")
    bill = "utility_interval" if rule_id == "UTIL-INTERVAL" else "utility_monthly"
    result = {}
    for name in ("history", bill):
        rows = relations.get(name, [])
        if type(rows) is not list:
            reject("/relations/" + name, "Expected relation rows")
        output = []
        for i, row in enumerate(rows):
            path = "/relations/" + name + "/" + str(i)
            if type(row) is not dict:
                reject(path, "Expected a row object")
            if row.get("equipmentId") != scope:
                reject(path + "/equipmentId", "Row identity differs from selected scope")
            if name == "history":

                def cell(role):
                    return row.get(bindings[role]["column"]) if role in bindings else None

                output.append(
                    (row.get("timestamp"), cell("electric_energy"), cell("electric_power"))
                )
            else:
                clock = "timestamp" if name == "utility_interval" else "billingPeriod"
                output.append((row.get(clock), row.get("energyJ")))
        result[name] = output
    return {
        "rule": rule_id,
        "scope": scope,
        "equipmentKind": equipment_kind,
        "thresholdSI": threshold,
        "relations": result,
    }
