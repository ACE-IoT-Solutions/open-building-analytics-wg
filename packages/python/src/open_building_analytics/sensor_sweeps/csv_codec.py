"""Owned tagged-cell CSV framing, independent of scientific dataframe semantics.

The reader follows strict=False comma/doublequote framing, without mutating the
process-wide csv.field_size_limit. Its own 131072-character field cap is explicit.
"""

from copy import deepcopy

from .integers import integer_text
from .contracts import SweepError, pointer
from .lexical import loads

FIELD_LIMIT = 131072
TRANSPORT = "openfdd-sensor-tagged-csv-v1"


def records(text: str):
    row, field = [], []
    state, position, started = "start", 0, False
    while position < len(text):
        char = text[position]
        position += 1
        if state == "quoted":
            if char == '"':
                state = "after_quote"
            else:
                field.append(char)
        elif state == "after_quote" and char == '"':
            field.append('"')
            state = "quoted"
        elif char == ",":
            row.append("".join(field))
            field = []
            state, started = "start", True
        elif char in "\r\n":
            if char == "\r" and position < len(text) and text[position] == "\n":
                position += 1
            if started or field or row or state != "start":
                row.append("".join(field))
            yield row
            row, field = [], []
            state, started = "start", False
        elif state == "start" and char == '"':
            state, started = "quoted", True
        else:
            field.append(char)
            state, started = "plain", True
        if len(field) > FIELD_LIMIT:
            raise SweepError("invalid_input", "/", "CSV field exceeds 131072 characters")
    if started or field or row or state != "start":
        row.append("".join(field))
        yield row


def cell(text: str, path: str):
    if text == "":
        return None
    try:
        value = loads(text)
    except SweepError as error:
        raise SweepError("invalid_input", path, error.message) from error
    if isinstance(value, (list, dict)):
        if type(value) is not dict or value.get("kind") not in {"binary64", "integer", "decimal"}:
            raise SweepError(
                "invalid_input", path, "CSV cell must be a scalar or explicit scalar tag"
            )
    return value


def assemble(raw: str | bytes | bytearray, configuration: dict) -> dict:
    """Called only after configuration/static admission and before any science."""
    if type(raw) not in {str, bytes, bytearray}:
        raise SweepError("invalid_input", "/", "CSV must be text or UTF-8 bytes")
    try:
        text = raw if type(raw) is str else bytes(raw).decode("utf-8")
    except UnicodeError as error:
        raise SweepError("invalid_input", "/", "CSV must be scalar UTF-8") from error
    if any(0xD800 <= ord(char) <= 0xDFFF for char in text):
        raise SweepError("invalid_input", "/", "CSV contains an unpaired Unicode surrogate")
    if configuration["transportPolicyId"] != TRANSPORT:
        raise SweepError(
            "invalid_configuration", "/transportPolicyId", "Unknown CSV transport policy"
        )
    request = deepcopy(configuration["requestTemplate"])
    frame = request["frames"][0]
    index_column = configuration["indexColumn"]
    expected = {index_column, *frame["columns"]}
    iterator = iter(records(text))
    header = next(iterator, None)
    if (
        header is None
        or not header
        or any(not name for name in header)
        or len(set(header)) != len(header)
    ):
        raise SweepError("invalid_input", "/header", "CSV requires unique nonempty headers")
    if set(header) != expected:
        unknown = next((name for name in header if name not in expected), index_column)
        raise SweepError(
            "invalid_input", pointer("/header", unknown), "CSV headers differ from declared columns"
        )
    index = frame["index"]
    target = "ticks" if index["kind"] == "datetime" else "values"
    if index[target] or any(column["values"] for column in frame["columns"].values()):
        raise SweepError(
            "invalid_configuration", "/requestTemplate", "CSV template arrays must be empty"
        )
    for number, row in enumerate(iterator):
        if len(row) != len(header):
            raise SweepError(
                "invalid_input", "/rows/" + str(number), "CSV row width differs from headers"
            )
        for name, text in zip(header, row, strict=True):
            value = cell(text, pointer("/rows/" + str(number), name))
            if name == index_column:
                if target == "ticks" and value is not None:
                    if not isinstance(value, int) or isinstance(value, bool):
                        raise SweepError(
                            "invalid_timestamp",
                            "/rows/" + str(number),
                            "Datetime tick must be an exact integer",
                        )
                    value = integer_text(value)
                index[target].append(value)
            else:
                frame["columns"][name]["values"].append(value)
    return request
