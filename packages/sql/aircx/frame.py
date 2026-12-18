"""Whole table and original identity admission; no clock evaluation or detector math."""

from .codec import Number
from .errors import Refusal, pointer


def _declared(binding):
    cohorts = [binding["proof"]["cohort"], *binding["cohorts"].values()]
    cohorts += [
        value
        for value in binding.get("optionalTargets", {}).values()
        if value.get("kind") != "absent"
    ]
    columns = {binding["identityColumn"]}
    columns.update(member["column"] for cohort in cohorts for member in cohort["members"])
    return columns


def validate(value, binding, lexical=False):
    if (
        type(value) is not dict
        or any(type(k) is not str for k in value)
        or set(value) != {"columns", "rows"}
    ):
        raise Refusal("invalid_shape", "/input")
    columns = value["columns"]
    if (
        type(columns) is not list
        or any(type(key) is not str or not key for key in columns)
        or len(set(columns)) != len(columns)
    ):
        raise Refusal("invalid_shape", "/input/columns")
    missing = sorted(pointer(key) for key in _declared(binding) - set(columns))
    if missing:
        raise Refusal("missing_column", "/input/columns/" + missing[0])
    rows = value["rows"]
    if type(rows) is not list or len(rows) > 9007199254740991:
        raise Refusal("invalid_shape", "/input/rows")
    errors = []
    for i, row in enumerate(rows):
        path = "/input/rows/" + str(i)
        if type(row) is not dict:
            errors.append((i, path))
            continue
        if any(type(k) is not str for k in row) or set(row) not in (
            {"values", "timestampUtc"},
            {"values", "epochMicroseconds"},
        ):
            errors.append((i, path))
        cells = row.get("values")
        if (
            type(cells) is not dict
            or any(type(k) is not str for k in cells)
            or set(cells) != set(columns)
        ):
            errors.append((i, path + "/values"))
        elif any(
            type(v) not in (int, float, str, bool, type(None))
            and not (lexical and type(v) is Number)
            for v in cells.values()
        ):
            errors.append((i, path + "/values"))
    if errors:
        raise Refusal("invalid_shape", min(errors)[1])
    identity = binding["identityColumn"]
    labels = [row["values"][identity] for row in rows]
    for i, label in enumerate(labels):
        if type(label) is not str:
            raise Refusal("invalid_shape", "/input/rows/" + str(i) + "/values/" + pointer(identity))
    if len(set(labels)) > 1:
        first = next(i for i, label in enumerate(labels) if label != labels[0])
        raise Refusal(
            "mixed_equipment", "/input/rows/" + str(first) + "/values/" + pointer(identity)
        )
    if labels and labels[0] != binding["equipmentId"]:
        raise Refusal("equipment_identity_mismatch", "/input/rows/0/values/" + pointer(identity))
    return rows


def cell(value, lexical):
    if type(value) in (int, float) or (lexical and type(value) is Number):
        try:
            return float(value)
        except (OverflowError, ValueError):
            # Cannot encode an out-of-binary64 integer in DOUBLE; source evidence
            # is unknown. Native SQL independently owns finite and unit validity.
            return None
    return None
