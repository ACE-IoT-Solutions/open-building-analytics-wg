"""Whole-table shape, identity and original clock admission before evaluation."""

from ._clock import parse_row_clock
from ._errors import Refusal, pointer


def admit_input(frame: object, binding: dict, zone) -> list:
    if not isinstance(frame, dict) or set(frame) != {"columns", "rows"}:
        raise Refusal("invalid_shape", "/input")
    columns, rows = frame["columns"], frame["rows"]
    if not isinstance(columns, list) or any(not isinstance(c, str) or not c for c in columns):
        raise Refusal("invalid_shape", "/input/columns")
    if len(set(columns)) != len(columns):
        raise Refusal("invalid_shape", "/input/columns")
    cohorts = [binding["proof"]["cohort"], *binding["cohorts"].values()]
    cohorts.extend(
        c for c in binding.get("optionalTargets", {}).values() if c.get("kind") != "absent"
    )
    required = {binding["identityColumn"]}
    required.update(m["column"] for c in cohorts for m in c["members"])
    missing = sorted(pointer(c) for c in required - set(columns))
    if missing:
        raise Refusal("missing_column", f"/input/columns/{missing[0]}")
    if not isinstance(rows, list) or len(rows) > 9007199254740991:
        raise Refusal("invalid_shape", "/input/rows")
    shape_errors = []
    for index, row in enumerate(rows):
        here = f"/input/rows/{index}"
        if not isinstance(row, dict):
            shape_errors.append((index, here))
            continue
        if set(row) not in ({"values", "timestampUtc"}, {"values", "epochMicroseconds"}):
            shape_errors.append((index, here))
        values = row.get("values")
        if not isinstance(values, dict) or set(values) != set(columns):
            shape_errors.append((index, f"{here}/values"))
        elif any(not isinstance(v, (int, float, str, bool, type(None))) for v in values.values()):
            shape_errors.append((index, f"{here}/values"))
    if shape_errors:
        raise Refusal("invalid_shape", min(shape_errors)[1])
    identity = binding["identityColumn"]
    labels = [row["values"][identity] for row in rows]
    for index, label in enumerate(labels):
        if not isinstance(label, str):
            raise Refusal("invalid_shape", f"/input/rows/{index}/values/{pointer(identity)}")
    if len(set(labels)) > 1:
        first = next(i for i, label in enumerate(labels) if label != labels[0])
        raise Refusal("mixed_equipment", f"/input/rows/{first}/values/{pointer(identity)}")
    if labels and labels[0] != binding["equipmentId"]:
        raise Refusal("equipment_identity_mismatch", f"/input/rows/0/values/{pointer(identity)}")
    admitted = []
    previous = None
    for index, row in enumerate(rows):
        path = f"/input/rows/{index}/timestamp"
        tick, local = parse_row_clock(row, zone, path)
        if previous is not None and tick <= previous:
            raise Refusal("invalid_timestamp", path)
        admitted.append((tick, local, row["values"]))
        previous = tick
    return admitted
