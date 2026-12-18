"""Owned wire shape/static phase, before frame construction or CSV payload access."""

from .contracts import PROFILES, SweepError, pointer

REQUEST = {"ruleId", "profileId", "frames", "paramsByRule", "context"}
FRAME = {
    "equipmentId",
    "equipmentKind",
    "equipmentType",
    "siteId",
    "buildingId",
    "pollSeconds",
    "index",
    "columns",
    "attributes",
    "weather",
}
CONTEXT = {"require_operational_gates", "apply_quality", "skip_weather_merge"}


class Issues:
    def __init__(self):
        self.rows = []

    def add(self, path, message, code="invalid_configuration"):
        self.rows.append((path, code, message))

    def object(self, value, path, required, allowed=None):
        if type(value) is not dict:
            self.add(path, "Expected an object")
            return False
        allowed = required if allowed is None else allowed
        for name in required - set(value):
            self.add(pointer(path, name), "Missing required field")
        for name in set(value) - allowed:
            self.add(pointer(path, name), "Unknown field")
        return not (required - set(value))

    def finish(self):
        if self.rows:
            path, code, message = sorted(self.rows)[0]
            raise SweepError(code, path, message)


def check_frame(spec, path, issues, weather=False):
    required = {"index", "columns", "attributes"} if weather else FRAME
    if not issues.object(spec, path, required, FRAME):
        return
    if not weather:
        for key in ["equipmentId", "equipmentKind", "equipmentType", "siteId", "buildingId"]:
            if type(spec[key]) is not str:
                issues.add(pointer(path, key), "Expected an exact string")
        poll = spec["pollSeconds"]
        if isinstance(poll, bool) or not isinstance(poll, (int, float, dict)):
            issues.add(pointer(path, "pollSeconds"), "Expected a numeric poll interval")
    if type(spec["attributes"]) is not dict:
        issues.add(pointer(path, "attributes"), "Expected an object")
    elif "sweep_limits" in spec["attributes"]:
        from .limit_validation import LimitShapeError, validate

        try:
            validate(spec["attributes"]["sweep_limits"])
        except (ValueError, TypeError, KeyError, IndexError, OverflowError) as error:
            relative = error.path if isinstance(error, LimitShapeError) else ""
            issues.add(pointer(path, "attributes") + "/sweep_limits" + relative, str(error))
    index = spec["index"]
    index_path = pointer(path, "index")
    if type(index) is not dict:
        issues.add(index_path, "Expected an index record")
        return
    if index.get("kind") == "datetime":
        if issues.object(index, index_path, {"kind", "unit", "timezone", "ticks"}):
            if index["unit"] not in ("s", "ms", "us", "ns"):
                issues.add(pointer(index_path, "unit"), "Unsupported datetime storage unit")
            if index["timezone"] is not None and type(index["timezone"]) is not str:
                issues.add(pointer(index_path, "timezone"), "Expected a timezone string or null")
        values = index.get("ticks")
    elif index.get("kind") == "non_datetime":
        if issues.object(index, index_path, {"kind", "dtype", "values"}):
            if index["dtype"] not in ("object", "float64", "int64"):
                issues.add(pointer(index_path, "dtype"), "Unsupported plain index storage")
        values = index.get("values")
    else:
        issues.add(pointer(index_path, "kind"), "Unsupported index kind")
        values = None
    if type(values) is not list:
        issues.add(index_path, "Index values must be an array")
    columns = spec["columns"]
    column_path = pointer(path, "columns")
    if type(columns) is not dict:
        issues.add(column_path, "Expected an object")
    else:
        for name, column in columns.items():
            p = pointer(column_path, name)
            if issues.object(column, p, {"dtype", "values"}):
                if column["dtype"] not in ("float64", "object"):
                    issues.add(pointer(p, "dtype"), "Unsupported plain series storage")
                if type(column["values"]) is not list:
                    issues.add(pointer(p, "values"), "Expected an array")
                elif type(values) is list and len(values) != len(column["values"]):
                    issues.add(
                        pointer(p, "values"), "Column length differs from index", "invalid_input"
                    )
    if not weather and spec["weather"] is not None:
        check_frame(spec["weather"], pointer(path, "weather"), issues, weather=True)


def request(selected, document):
    issues = Issues()
    if issues.object(document, "", REQUEST):
        if document["ruleId"] != selected:
            issues.add("/ruleId", "Request rule differs from selected rule")
        if document["profileId"] != PROFILES[selected]:
            issues.add("/profileId", "Request profile differs from selected profile")
        if document["paramsByRule"] is not None and type(document["paramsByRule"]) is not dict:
            issues.add("/paramsByRule", "Expected an object")
        if issues.object(document["context"], "/context", CONTEXT):
            for key, value in document["context"].items():
                if type(value) is not bool:
                    issues.add(pointer("/context", key), "Expected a Boolean flag")
        if type(document["frames"]) is not list:
            issues.add("/frames", "Expected an array")
        else:
            for position, frame in enumerate(document["frames"]):
                check_frame(frame, "/frames/" + str(position), issues)
    issues.finish()
    return document


def csv_configuration(selected, configuration):
    issues = Issues()
    if issues.object(configuration, "", {"transportPolicyId", "requestTemplate", "indexColumn"}):
        if configuration["transportPolicyId"] != "openfdd-sensor-tagged-csv-v1":
            issues.add("/transportPolicyId", "Unknown CSV transport policy")
        if type(configuration["indexColumn"]) is not str or not configuration["indexColumn"]:
            issues.add("/indexColumn", "Expected a nonempty reserved index header")
    issues.finish()
    template = request(selected, configuration["requestTemplate"])
    if len(template["frames"]) != 1:
        raise SweepError(
            "invalid_configuration", "/requestTemplate/frames", "CSV requires exactly one frame"
        )
    frame = template["frames"][0]
    if configuration["indexColumn"] in frame["columns"]:
        raise SweepError(
            "invalid_configuration", "/indexColumn", "Index header collides with a data column"
        )
    key = "ticks" if frame["index"]["kind"] == "datetime" else "values"
    if frame["index"][key] or any(column["values"] for column in frame["columns"].values()):
        raise SweepError(
            "invalid_configuration", "/requestTemplate", "CSV template arrays must be empty"
        )
    return configuration
