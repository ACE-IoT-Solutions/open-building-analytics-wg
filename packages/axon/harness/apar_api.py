"""Private APAR typed orchestration; compiled Axon alone owns scientific calculations."""

import csv
import hashlib
import json
import uuid
from pathlib import Path
from typing import Any

from packages.axon.harness.apar_metadata import authority, strict_card
from packages.axon.harness.apar_policy import NOTES, PATH
from packages.axon.harness.run import csv_number, execute_script
from packages.axon.harness.source_transport import SourceError, literal
from scripts.apar_sql_custody import before_sql_bytes

IDS = tuple(f"apar.r{number:02}" for number in range(1, 29))


class APARError(ValueError):
    def __init__(self, code: str, path: str, message: str):
        super().__init__(message)
        self.code, self.path = code, path

    def envelope(self) -> dict[str, str]:
        return {"code": self.code, "path": self.path, "message": str(self)}


def same(a: Any, b: Any) -> bool:
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if type(a) in (int, float) and type(b) in (int, float):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[key], b[key]) for key in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def selected_card(repository: Path, rule_id: Any) -> dict:
    if type(rule_id) is not str or rule_id not in IDS:
        raise APARError("not_implemented", "/ruleId", "Unknown exact APAR selector")
    path = repository / f"rules/apar/r{rule_id[-2:]}/card.yaml"
    try:
        card = strict_card(path)
    except (OSError, ValueError) as error:
        raise APARError("invalid_configuration", "/card", "Malformed physical card") from error
    implementations = card.get("implementations")
    if not isinstance(implementations, dict):
        raise APARError("not_implemented", "/ruleId", "APAR Axon capability unavailable")
    target = implementations.get("axon")
    if (
        not isinstance(target, dict)
        or type(target.get("status")) is not str
        or target["status"] not in {"implemented", "verified"}
        or type(target.get("path")) is not str
        or target["path"] != PATH
        or not (repository / PATH).is_file()
    ):
        raise APARError("not_implemented", "/ruleId", "APAR Axon capability unavailable")
    baseline = authority()["cards"][rule_id]
    try:
        relative = path.relative_to(repository).as_posix()
        reviewed = json.loads(before_sql_bytes(repository, relative, path.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise APARError("invalid_configuration", "/card", "Unreviewed SQL capability") from error
    old = baseline["implementations"]["axon"]
    permitted = {**old, "status": target["status"], "path": target["path"]}
    if target.get("notes") == NOTES:
        permitted["notes"] = NOTES
    peeled = {
        **reviewed,
        "implementations": {**reviewed["implementations"], "axon": old},
    }
    if not same(target, permitted) or not same(peeled, baseline):
        raise APARError("invalid_configuration", "/card", "Physical card differs from authority")
    return card


def batch(streaming: Any) -> None:
    if streaming is not False:
        raise APARError("unsupported_streaming", "/streaming", "APAR is batch-only")


def no_nonfinite(token: str):
    raise ValueError("Non-JSON numeric token: " + token)


def parse_native(stdout: str) -> Any:
    prefix = "OBA_APAR_ERROR:"
    if prefix in stdout:
        raw = stdout.split(prefix, 1)[1]
        value, _ = json.JSONDecoder(parse_constant=no_nonfinite).raw_decode(raw)
        raise APARError(value["code"], value["path"], value["message"])
    try:
        return json.loads(
            stdout.split("OBA_BEGIN\n", 1)[1].split("\nOBA_END", 1)[0],
            parse_constant=no_nonfinite,
        )
    except (IndexError, ValueError) as error:
        raise APARError(
            "invalid_runtime", "", "Native APAR envelope absent or malformed"
        ) from error


def verify_card_witness(repository: Path) -> None:
    witness_path = repository / "packages/axon/build/apar-card-witness.json"
    try:
        witness = json.loads(witness_path.read_text())
        expected = {f"rules/apar/r{n:02}/card.yaml" for n in range(1, 29)}
        if (
            not isinstance(witness, dict)
            or witness.get("schemaVersion") != "oba-apar-axon-card-witness-v1"
            or not isinstance(witness.get("cards"), dict)
            or set(witness["cards"]) != expected
        ):
            raise ValueError("Incomplete APAR card witness")
        from packages.axon.harness.apar_metadata import AUTHORITY_SHA

        if witness.get("authoritySha256") != AUTHORITY_SHA:
            raise ValueError("Unbound APAR authority witness")
        artifact = repository / "packages/axon/lib/xeto/aceiot.oba.xetolib"
        if hashlib.sha256(artifact.read_bytes()).hexdigest() != witness.get("librarySha256"):
            raise ValueError("Different compiled APAR artifact")
        for relative in sorted(expected):
            digest = witness["cards"][relative]
            if not isinstance(digest, str) or len(digest) != 64:
                raise ValueError("Malformed APAR card digest")
            if hashlib.sha256((repository / relative).read_bytes()).hexdigest() != digest:
                raise ValueError("Physical APAR card changed since compilation")
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise APARError(
            "invalid_runtime", "", "Current compiled APAR card witness required"
        ) from error


def invoke(repository: Path, function: str, request: dict) -> dict:
    if function not in {
        "obaAparPreflightConfig",
        "obaAparEvaluate",
        "obaAparEvaluateUtc",
        "obaAparEvaluateNanoseconds",
    }:
        raise APARError("invalid_configuration", "", "Unknown fixed APAR API function")
    verify_card_witness(repository)
    try:
        script = "request: " + literal(request) + "\n"
    except SourceError as error:
        raise APARError(error.code, error.path, str(error)) from error
    script += f"result: {function}(request)\n"
    script += 'echo("OBA_BEGIN"); echo(obaAparJson(result)); echo("OBA_END")\n'
    stdout = execute_script(
        script,
        label="apar-private-" + uuid.uuid4().hex,
        library=True,
        repository=repository,
        isolated_inputs=False,
        output_error_parser=parse_native,
    )
    result = parse_native(stdout)
    if not isinstance(result, dict):
        raise APARError("invalid_runtime", "", "Native APAR object required")
    return result


def preflight_config(repository, rule_id, params, binding, streaming):
    selected_card(repository, rule_id)
    batch(streaming)
    config = {"ruleId": rule_id, "params": params, "aparBinding": binding, "streaming": False}
    if invoke(repository, "obaAparPreflightConfig", config) != {"ready": True}:
        raise APARError("invalid_runtime", "", "Native configuration preflight failed")
    return config


def complete(result: dict) -> dict:
    if set(result) != {"raw", "confirmed", "diagnostics", "timeline", "summary"}:
        raise APARError("invalid_runtime", "", "Complete five-field APAR output required")
    return result


def evaluate_apar(repository, rule_id, data, params=None, *, apar_binding, streaming=False):
    config = preflight_config(repository, rule_id, params, apar_binding, streaming)
    return complete(invoke(repository, "obaAparEvaluate", {**config, "input": data}))


def csv_input(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            headers = next(reader, None)
            if (
                not headers
                or any(not name for name in headers)
                or len(headers) != len(set(headers))
            ):
                raise APARError("invalid_input", "/columns", "Unique nonempty CSV headers required")
            if "timestamp_utc" not in headers:
                raise APARError("missing_column", "/columns/timestamp_utc", "UTC column required")
            # Match the original DictReader record domain: ignore physical blank lines,
            # retain quoted-empty, whitespace and explicit empty-field records.
            rows = [row for row in reader if row]
    except (csv.Error, UnicodeError) as error:
        raise APARError("invalid_input", "/columns", "Malformed UTF8 CSV records") from error
    for index, row in enumerate(rows):
        if len(row) != len(headers):
            raise APARError("invalid_input", f"/rows/{index}", "CSV row width differs")
    clock = headers.index("timestamp_utc")
    return {
        "timestamps": [row[clock] for row in rows],
        "columns": {
            name: [
                row[column] if name == "equipment_id" else csv_number(row[column]) for row in rows
            ]
            for column, name in enumerate(headers)
            if name != "timestamp_utc"
        },
    }


def read_configuration(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"), parse_constant=no_nonfinite)
    except (UnicodeError, ValueError) as error:
        raise APARError(
            "invalid_configuration", "", "Strict UTF8 JSON configuration required"
        ) from error


def evaluate_apar_csv(
    repository, rule_id, input_path, params_path, binding_path, *, streaming=False
):
    selected_card(repository, rule_id)
    batch(streaming)
    params = {} if params_path is None else read_configuration(Path(params_path))
    binding = read_configuration(Path(binding_path))
    config = preflight_config(repository, rule_id, params, binding, streaming)
    data = csv_input(Path(input_path))
    return complete(invoke(repository, "obaAparEvaluateUtc", {**config, "input": data}))
