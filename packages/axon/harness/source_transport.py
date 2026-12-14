"""Typed Source-profile transport only; numerical evaluation remains compiled Axon."""

import csv
import hashlib
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "packages/axon"
NATIVE = PACKAGE / "native/openfdd_profile"
REGISTRY_SHA = "98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6"
ORDER = (
    "constants",
    "limbs",
    "numeric",
    "binary64",
    "clock",
    "ratio",
    "thresholds",
    "json",
    "primitive",
    "registry",
    "binding",
    "parameters",
    "frame",
    "predicates_a",
    "predicates_b",
    "temporal",
    "fc4",
    "summary",
    "diagnostics",
    "engine",
)


class SourceError(ValueError):
    def __init__(self, code: str, message: str, path: str = ""):
        super().__init__(message)
        self.code, self.path = code, path

    def envelope(self) -> dict[str, str]:
        return {"code": self.code, "path": self.path, "message": str(self)}


def registry() -> dict[str, Any]:
    path = NATIVE / "bindings.json"
    if hashlib.sha256(path.read_bytes()).hexdigest() != REGISTRY_SHA:
        raise SourceError("invalid_runtime", "Immutable Source registry differs")
    return json.loads(path.read_text())


def literal(value: Any) -> str:
    """Retain null key presence; turn unrepresentable typed numbers into native nonfinite evidence."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False).replace("$", r"\$")
    if isinstance(value, dict):
        return (
            "{"
            + ",".join(
                literal(k) + ":" + ("na()" if v is None else literal(v)) for k, v in value.items()
            )
            + "}"
        )
    if isinstance(value, list):
        return "[" + ",".join(literal(v) for v in value) + "]"
    if not isinstance(value, (int, float)):
        raise SourceError("invalid_input", "Only typed JSON values are supported")
    try:
        number = float(value)
    except OverflowError:
        return "negInf()" if value < 0 else "posInf()"
    if not math.isfinite(number):
        return "nan()" if math.isnan(number) else "negInf()" if number < 0 else "posInf()"
    return repr(value) if isinstance(value, int) and abs(value) <= 2**53 else repr(number)


def csv_input(path: Path) -> dict[str, Any]:
    from packages.axon.harness.run import csv_number

    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            headers = next(reader)
        except StopIteration as error:
            raise SourceError("invalid_input", "CSV header required", "/columns") from error
        if len(headers) != len(set(headers)) or "timestamp_utc" not in headers:
            raise SourceError(
                "invalid_input", "Unique headers and timestamp_utc required", "/columns"
            )
        try:
            rows = list(reader)
        except (csv.Error, UnicodeError) as error:
            raise SourceError("invalid_input", "Malformed UTF8 CSV records", "/columns") from error
    if any(len(row) != len(headers) for row in rows):
        raise SourceError("invalid_input", "Every CSV record must match header width", "/columns")
    clock = headers.index("timestamp_utc")
    return {
        "timestamps": [row[clock] for row in rows],
        "columns": {
            name: [row[i] if name == "equipment_id" else csv_number(row[i]) for row in rows]
            for i, name in enumerate(headers)
            if i != clock
        },
    }


def parse_native(stdout: str) -> Any:
    prefix = "OBA_SOURCE_ERROR:"
    if prefix in stdout:
        raw = stdout.split(prefix, 1)[1]
        value, _ = json.JSONDecoder().raw_decode(raw)
        raise SourceError(value["code"], value["message"], value["path"])
    try:
        return json.loads(stdout.split("OBA_BEGIN\n", 1)[1].split("\nOBA_END", 1)[0])
    except (IndexError, json.JSONDecodeError) as error:
        raise SourceError(
            "invalid_runtime", "Compiled Source output was absent or malformed"
        ) from error
