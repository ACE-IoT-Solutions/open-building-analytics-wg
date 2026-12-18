"""Read-only VPACC metadata, calibration and fixture validation; no CUSUM evaluator."""

import math
from numbers import Real
from pathlib import Path
import json
from typing import Any, cast

import jsonschema

from scripts.vpacc_clock import ClockError, coordinate_microseconds
from scripts.vpacc_sql_custody import IDS as SQL_IDS, NOTES as SQL_NOTES, query_path

ROOT = Path(__file__).resolve().parents[1]
POLICY = "oba-vpacc-6964-corrected-60s-v1"


def definition(card, root=ROOT):
    selected = card.get("pipeline", {}).get("vpacc")
    if selected is None:
        return None
    if not isinstance(selected, dict):
        raise ValueError("VPACC pipeline must be an object")
    if selected.get("policyId") != POLICY:
        raise ValueError("Unknown VPACC operational policy")
    registry = json.loads((root / "spec/vpacc/registry.json").read_text())
    channel = selected.get("channel")
    if not isinstance(channel, str):
        raise ValueError("Unknown VPACC channel")
    for entry in registry["channels"]:
        if entry["channel"] == "vpacc." + channel:
            return entry
    raise ValueError("Unknown VPACC channel")


def finite(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, ValueError):
        return False


def available(channel, structural):
    required = {
        "vpacc.airflow": ["pressureIndependent"],
        "vpacc.zone-temperature": ["usableHeating"],
        "vpacc.reheat-differential": ["reheatInstalled", "dischargeSensorInstalled"],
    }.get(channel)
    if required is None:
        return None
    if any(type(structural.get(key)) is not bool for key in required):
        return None
    return all(structural[key] for key in required)


def validate_binding(card, binding, root=ROOT):
    """Return semantic refusals without reading or evaluating observation values."""
    entry = definition(card, root)
    if entry is None:
        target = card.get("implementations", {}).get("sql", {})
        path = target.get("path") if type(target) is dict else None
        if type(path) is str and path.startswith("packages/sql/vpacc/"):
            return ["VPACC SQL path requires the exact VPACC pipeline"]
        return ["VPACC binding requires explicit VPACC pipeline"]
    if not isinstance(binding, dict):
        return ["invalid_configuration: VPACC binding must be an object"]
    errors = []
    if binding.get("policyId") != POLICY or binding.get("channel") != card["id"]:
        errors.append("invalid_configuration: VPACC policy/channel mismatch")
    hardware = binding.get("hardwareId")
    if not isinstance(hardware, str) or not hardware.strip():
        errors.append("invalid_binding: hardwareId must be explicit")
    structural = binding.get("structural", {})
    selected = available(card["id"], structural) if isinstance(structural, dict) else None
    if selected is None:
        errors.append("invalid_configuration: explicit channel qualification required")
        return errors
    if not selected:
        return errors
    if card["id"] == "vpacc.reheat-differential":
        pair = binding.get("temperaturePair")
        if not isinstance(pair, dict) or pair.get("kind") not in (
            "own-reheat-path",
            "qualified-serving-AHU-approximation",
        ):
            errors.append("invalid_binding: qualified own reheat reference pair required")
        elif not isinstance(pair.get("description"), str) or not pair["description"].strip():
            errors.append("invalid_binding: explicit thermal path provenance required")
        elif pair["kind"] == "qualified-serving-AHU-approximation" and (
            not isinstance(pair.get("servingAhuId"), str) or not pair["servingAhuId"].strip()
        ):
            errors.append("invalid_binding: serving AHU identity cannot be inferred")
    roles = binding.get("roles", {})
    if not isinstance(roles, dict) or set(roles) != set(entry["roles"]):
        errors.append("invalid_binding: exact semantic role bindings required")
    else:
        for name, role_name in entry["roles"].items():
            item = roles[name]
            if not isinstance(item, dict) or item.get("unit") != entry["roleUnits"][name]:
                errors.append(f"invalid_binding: {name} unit mismatch")
            elif not isinstance(item.get("column"), str) or not item["column"]:
                errors.append(f"invalid_binding: {name} needs explicit column")
            elif item["column"] != role_name:
                errors.append(f"invalid_binding: {name} requires its materialized canonical column")
    calibration = binding.get("calibration")
    if not isinstance(calibration, dict):
        return errors + ["invalid_calibration: available channel requires commissioning"]
    expected = {
        "hardwareId": hardware,
        "channel": card["id"],
        "errorDefinition": entry["errorDefinition"],
        "quantity": entry["quantity"],
        "unit": entry["errorUnit"],
        "cadenceSeconds": 60,
    }
    for name, value in expected.items():
        if calibration.get(name) != value:
            errors.append(f"invalid_calibration: {name} identity mismatch")
    for name in ("mu", "sigma", "kPlus", "kMinus", "hPlus", "hMinus"):
        value = calibration.get(name)
        if not finite(value):
            errors.append(f"invalid_calibration: {name} must be finite numeric")
            continue
        converted = float(cast(Real, value))
        if name in ("sigma", "hPlus", "hMinus") and converted <= 0:
            errors.append(f"invalid_calibration: {name} must be positive")
        elif name in ("kPlus", "kMinus") and converted < 0:
            errors.append(f"invalid_calibration: {name} must be nonnegative")
    provenance = calibration.get("provenance")
    if not isinstance(provenance, dict) or any(
        not isinstance(provenance.get(key), str) or not provenance[key].strip()
        for key in ("kind", "trainingInterval", "estimator")
    ):
        errors.append("invalid_calibration: qualified commissioning provenance required")
    return errors


def validate_vpacc(card, root=ROOT):
    """Bind authored procedural text and typed mathematical locals to the fixed registry."""
    try:
        entry = definition(card, root)
    except (ValueError, KeyError, OSError) as error:
        return [str(error)]
    if entry is None:
        return (
            ["VPACC mathematical locals require an explicit VPACC pipeline"]
            if any("vpaccOperand" in item for item in card.get("math", {}).get("symbols", []))
            else []
        )
    errors = []
    if card.get("status") != "draft":
        errors.append("VPACC cards remain draft after scoped native implementation")
    native_paths = {
        "python": "packages/python/src/open_building_analytics/vpacc/public.py",
        "rust": "packages/rust/crates/oba-rules/src/vpacc/mod.rs",
        "r": "packages/r/R/vpacc-api.R",
        "sql": query_path(entry["channel"].removeprefix("vpacc.")),
    }
    for language, item in card.get("implementations", {}).items():
        unavailable = item.get("status") == "not_implemented" and item.get("path") is None
        admitted = (
            language in native_paths
            and item.get("status") == "implemented"
            and item.get("path") == native_paths[language]
        )
        if not (unavailable or admitted):
            errors.append(f"VPACC {language} capability differs from scoped native admission")
        if (
            language == "sql"
            and admitted
            and (
                type(card.get("id")) is not str
                or card["id"] not in SQL_IDS
                or item.get("expressible") is not True
                or item.get("reason") is not None
                or item.get("notes") != SQL_NOTES
                or not (root / native_paths["sql"]).is_file()
            )
        ):
            errors.append("VPACC SQL requires the exact reviewed source capability")
    for key, expected in (
        ("id", entry["channel"]),
        ("family", "vpacc"),
        ("specVersion", "0.4.0"),
        ("logic", entry["logic"]),
        ("math", entry["math"]),
    ):
        if card.get(key) != expected:
            errors.append(f"VPACC {key} differs from reviewed procedural registry")
    if {role["name"] for role in card["roles"]["required"]} != set(entry["roles"].values()):
        errors.append("VPACC required role inventory differs from registry")
    if card["roles"]["optional"]:
        errors.append("VPACC initial channel has no inferred optional role")
    registered = {
        role["name"]: role
        for role in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    for role in card["roles"]["required"]:
        expected_role = registered.get(role["name"], {})
        if role["quantityKind"] != expected_role.get("quantityKind") or role[
            "unit"
        ] != expected_role.get("unit"):
            errors.append("VPACC role quantity/unit differs from its registered physical scope")
    if card["parameters"] != entry["parameters"]:
        errors.append("VPACC reporting parameters differ from registry")
    for item in card["math"]["symbols"]:
        operand = entry["operands"].get(item.get("vpaccOperand"))
        if operand is None or item["unit"] != operand["unit"]:
            errors.append("VPACC procedural operand unit/name mismatch")
        if any(key in item for key in ("role", "parameter", "stage", "sourceOperand")):
            errors.append("VPACC procedural local cannot borrow another operand namespace")
    return errors


def validate_case_binding(card, case, root=ROOT):
    if "vpacc" not in card.get("pipeline", {}):
        return ["VPACC binding outside VPACC card"] if "vpaccBinding" in case else []
    binding = case.get("vpaccBinding")
    if not isinstance(binding, dict):
        return ["VPACC case requires explicit binding/calibration"]
    return validate_binding(card, binding, root)


def fixture_admission(card, case, fieldnames, rows, root=ROOT):
    """Validate only binding/CSV shape and exact supplied clock grammar, never channel math."""
    errors = validate_case_binding(card, case, root)
    if errors:
        return errors[0].split(":", 1)[0]
    if available(card["id"], case["vpaccBinding"]["structural"]) is False:
        return None
    required = {item["name"] for item in card["roles"]["required"]}
    if len(fieldnames) != len(set(fieldnames)) or not required.issubset(fieldnames):
        return "missing_column"
    if "timestamp_utc" not in fieldnames or "equipment_id" not in fieldnames:
        return "missing_column"
    if any(None in row for row in rows) or (
        "typedInput" not in case and any(None in row.values() for row in rows)
    ):
        return "invalid_configuration"
    if any(row.get("equipment_id") != case["vpaccBinding"]["hardwareId"] for row in rows):
        return "invalid_binding"
    previous: int | None = None
    origin: int | None = None
    for row in rows:
        try:
            current = coordinate_microseconds(row.get("timestamp_utc", ""))
        except ClockError:
            return "invalid_timestamp"
        if previous is not None and current <= previous:
            return "invalid_timestamp"
        origin = current if origin is None else origin
        if (current - origin) % 60_000_000:
            return "invalid_timestamp"
        previous = current
    return None


def validate_admission_controls(root=ROOT):
    """Check independent configuration controls and provenance; never channel recurrences."""
    import hashlib

    errors, identities = [], set()
    document = json.loads((root / "spec/vpacc-admission-control.schema.json").read_text())
    validator_class = cast(Any, jsonschema.validators.validator_for(document))
    schema = validator_class(document)
    paths = sorted((root / "spec/vpacc/admission").glob("*/*.json"))
    projection = json.loads(
        (root / "docs/evidence/c5-metadata-admission/admission-projection.json").read_text()
    )["records"]
    expected_paths = [item["target"] for item in projection]
    if len(expected_paths) != 115 or len(set(expected_paths)) != 115:
        errors.append("VPACC admission provenance needs 115 unique frozen controls")
    if {path.relative_to(root).as_posix() for path in paths} != set(expected_paths):
        errors.append("VPACC admission-control membership differs from frozen projection")
    for path in paths:
        control = json.loads(path.read_text())
        if not schema.is_valid(control):
            errors.append(f"{path}: invalid admission-control structure")
            continue
        identity = control["id"]
        if identity in identities:
            errors.append(f"{path}: duplicate admission-control identity")
        identities.add(identity)
        channel = control["cardId"].split(".", 1)[1]
        card = json.loads((root / "rules/vpacc" / channel / "card.yaml").read_text())
        basis = control["basis"]
        source = root / basis["frozenPath"]
        if hashlib.sha256(source.read_bytes()).hexdigest() != basis["frozenSha256"]:
            errors.append(f"{path}: stale frozen admission-control provenance")
        frozen = json.loads(source.read_text())
        if identity != control["cardId"] + "." + frozen["id"]:
            errors.append(f"{path}: admission-control source identity mismatch")
        if basis["correction"]:
            frozen = json.loads((root / basis["correction"]).read_text())
        if control["expected"] != frozen["expectedAdmission"]:
            errors.append(f"{path}: expected admission differs from frozen hand control")
        given = control["input"]
        refusal = fixture_admission(
            card, {"vpaccBinding": given["binding"]}, given["fieldnames"], given["rows"], root
        )
        expected = control["expected"]
        if expected["accepted"]:
            if (
                refusal is not None
                or available(card["id"], given["binding"]["structural"]) is not False
            ):
                errors.append(f"{path}: structural omission unexpectedly refused or assessed")
        elif refusal != expected["reason"]:
            errors.append(f"{path}: admission reason {refusal} differs from hand control")
    return len(identities), errors
