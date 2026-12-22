"""Validate cards, linked evidence and vector fixtures without running an implementation."""

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any, cast

import jsonschema
import referencing

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.source_screening import (
    validate_card as validate_screening,
    validate_case as validate_screening_case,
)
from scripts.logic_tools import analyse
from scripts.card_document import read_card
from scripts.source_profiles import validate_profile
from scripts.apar_profiles import validate_apar
from scripts.vpacc_profiles import fixture_admission, validate_admission_controls
from scripts.unitary_metadata import validate_shared_clock, validate_unitary

ROOT = Path(__file__).resolve().parents[1]
MINIMUM_KINDS = {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}


def validator(name, root=ROOT):
    schema = json.loads((root / "spec" / name).read_text())
    resources = []
    for filename in (
        "logic.schema.json",
        "apar-logic.schema.json",
        "apar-binding.schema.json",
        "vpacc-binding.schema.json",
        "vpacc-vector-expected.schema.json",
    ):
        path = root / "spec" / filename
        if not path.exists():
            continue
        document = json.loads(path.read_text())
        resource = referencing.Resource.from_contents(document)
        resources.extend([(document.get("$id", filename), resource), (filename, resource)])
    registry = referencing.Registry().with_resources(resources)
    for schema_path in [
        *(root / "spec").glob("unitary-*.schema.json"),
        *(root / "spec").glob("aircx-*.schema.json"),
    ]:
        extra = json.loads(schema_path.read_text())
        registry = registry.with_resource(extra["$id"], referencing.Resource.from_contents(extra))
    validator_class = jsonschema.validators.validator_for(schema)
    return cast(Any, validator_class)(schema, registry=registry)


def validate(root=ROOT, selected_rules=None):
    errors, ids = [], set()
    verified_claims = []
    vpacc_definitions = False
    sources = {s["id"] for s in json.loads((root / "spec/sources.json").read_text())["sources"]}
    role_file = root / "spec/roles/oba-roles.json"
    role_definitions = (
        {r["name"]: r for r in json.loads(role_file.read_text())["roles"]}
        if role_file.exists()
        else {}
    )
    roles = set(role_definitions)
    card_validator = validator("rule-card.schema.json", root=root)
    case_validator = validator("vector-case.schema.json", root=root)
    expected_validator = validator("vector-expected.schema.json", root=root)

    def schema_errors(v, value, label):
        for error in v.iter_errors(value):
            location = ".".join(map(str, error.absolute_path))
            errors.append(f"{label}:{location}: {error.message}")

    cards = sorted((root / "rules").glob("*/*/card.yaml"))
    checked_cards = []
    for path in cards:
        card = read_card(path)
        label = str(path.relative_to(root))
        if selected_rules is not None and card.get("id") not in selected_rules:
            if card.get("id") in ids:
                errors.append(f"{label}: duplicate rule id {card.get('id')}")
            ids.add(card.get("id"))
            continue
        checked_cards.append(path)
        before = len(errors)
        schema_errors(card_validator, card, label)
        if len(errors) > before:
            continue
        vpacc_definitions = vpacc_definitions or "vpacc" in card["pipeline"]
        if card["id"] in ids:
            errors.append(f"{label}: duplicate id {card['id']}")
        ids.add(card["id"])
        compatibility = root / "spec/compatibility.json"
        readable = (
            json.loads(compatibility.read_text())["readableCardVersions"]
            if compatibility.exists()
            else [(root / "spec/VERSION").read_text().strip()]
        )
        if card["specVersion"] not in readable:
            errors.append(f"{label}: specVersion is not supported by spec compatibility")
        if "terminalSetback" in card["pipeline"]:
            from scripts.terminal_setback.validate import validate_card as validate_setback

            errors.extend(f"{label}: terminal setback: {e}" for e in validate_setback(path, root))
            continue
        if "zoneComfort" in card["pipeline"]:
            from scripts.zone_comfort.validate import validate_card as validate_zone

            errors.extend(f"{label}: zone: {e}" for e in validate_zone(path, root))
            continue
        if "utilitySIAggregate" in card["pipeline"]:
            from scripts.utility_si_metadata import validate_card as validate_utility_si

            errors.extend(f"{label}: utility SI: {e}" for e in validate_utility_si(path, root))
            continue
        if "condenserWaterPrimary" in card["pipeline"]:
            from scripts.cw_primary.validate import validate_card as validate_cw_primary

            errors.extend(f"{label}: CW primary: {e}" for e in validate_cw_primary(path, root))
            continue
        if "chilledWaterLowDelta" in card["pipeline"]:
            from scripts.chilled_water.validate import validate_card as validate_chilled_water

            errors.extend(
                f"{label}: CHW aggregate: {e}" for e in validate_chilled_water(path, root)
            )
            continue
        if "minimumOutdoorAir" in card["pipeline"]:
            from scripts.minimum_oa.validate import validate_card as validate_minimum_oa

            errors.extend(f"{label}: OA aggregate: {e}" for e in validate_minimum_oa(path, root))
            continue
        if "scheduleRuntime" in card["pipeline"]:
            from scripts.schedule_runtime_metadata import (
                validate_custody,
                validate_schedule_runtime,
            )

            errors.extend(
                f"{label}: schedule/runtime: {e}" for e in validate_schedule_runtime(path, root)
            )
            errors.extend(validate_custody(root))
            continue
        if "resetTrim" in card["pipeline"]:
            from scripts.reset_trim_metadata import validate_custody, validate_reset_trim

            errors.extend(f"{label}: RESET/TRIM: {e}" for e in validate_reset_trim(path, root))
            errors.extend(validate_custody(root))
            continue
        if "economizerScreening" in card["pipeline"]:
            from scripts.economizer_metadata import validate_economizer

            errors.extend(f"{label}: economizer: {e}" for e in validate_economizer(path, root))
            continue
        if "aircx" in card["pipeline"]:
            from scripts.aircx_metadata import validate_aircx

            errors.extend(f"{label}: AIRCx: {error}" for error in validate_aircx(path, root))
            continue
        if "unitary" in card["pipeline"]:
            errors.extend(f"{label}: unitary: {error}" for error in validate_unitary(path, root))
            continue
        errors.extend(f"{label}: profile: {error}" for error in validate_profile(card, root))
        errors.extend(f"{label}: APAR: {error}" for error in validate_apar(card, root))
        errors.extend(f"{label}: screening: {e}" for e in validate_screening(card, root))
        for source in card["sources"]:
            if source["id"] not in sources:
                errors.append(f"{label}: unknown source {source['id']}")
        for parameter in card["parameters"]:
            if parameter["defaultSource"] not in sources:
                errors.append(f"{label}: unknown defaultSource {parameter['defaultSource']}")
            if not parameter["min"] <= parameter["default"] <= parameter["max"]:
                errors.append(f"{label}: parameter {parameter['name']} default outside bounds")
        for role in card["roles"]["required"] + card["roles"]["optional"]:
            if role["name"] not in roles:
                errors.append(f"{label}: unregistered role {role['name']}")
            else:
                canonical = role_definitions[role["name"]]
                if role["unit"] != canonical["unit"]:
                    errors.append(f"{label}: role {role['name']} unit differs from registry")
                if role.get("allowedValues") != canonical.get("allowedValues"):
                    errors.append(
                        f"{label}: role {role['name']} allowedValues differ from registry"
                    )
        errors.extend(f"{label}: logic: {error}" for error in analyse(card, root)["errors"])
        if card["status"] != "draft" and not card["reviewers"]:
            errors.append(f"{label}: {card['status']} requires named reviewer evidence")
        if card["status"] == "verified":
            verified_claims.append(card["id"])

        for figure in card["figures"]:
            if not (path.parent / figure["path"]).is_file():
                errors.append(f"{label}: missing figure {figure['path']}")
        qualified_presentation = (
            "apar" in card["pipeline"]
            or "profile" in card["pipeline"]
            or "vpacc" in card["pipeline"]
            or "inputEligibility" in card["pipeline"]
            or any("stage" in symbol for symbol in card["math"]["symbols"])
        )
        if qualified_presentation:
            logic_figures = [figure for figure in card["figures"] if figure["kind"] == "logic"]
            if not logic_figures:
                errors.append(f"{label}: staged operands require a logic presentation figure")
            expected_presentation = analyse(card, root)
            for figure in logic_figures:
                figure_path = path.parent / figure["path"]
                if not figure_path.is_file():
                    continue
                try:
                    presented = json.loads(figure_path.read_text())
                except (ValueError, OSError):
                    errors.append(f"{label}: invalid logic presentation JSON")
                    continue
                if not isinstance(presented, dict) or any(
                    presented.get(key) != expected_presentation.get(key)
                    for key in ("graph", "eligibility", "latex")
                ):
                    errors.append(
                        f"{label}: stale staged logic presentation; regenerate with logic_tools.py"
                    )
        parameter_names = [p["name"] for p in card["parameters"]]
        if len(parameter_names) != len(set(parameter_names)):
            errors.append(f"{label}: duplicate parameter names")
        role_names = [r["name"] for r in card["roles"]["required"] + card["roles"]["optional"]]
        if len(role_names) != len(set(role_names)):
            errors.append(f"{label}: duplicate role names")
        window_roles = {w["role"] for w in card["pipeline"].get("smoothing", {}).get("windows", [])}
        symbol_texts = [symbol["symbol"] for symbol in card["math"]["symbols"]]
        for symbol in card["math"]["symbols"]:
            if "stage" in symbol:
                if symbol_texts.count(symbol["symbol"]) > 1:
                    errors.append(f"{label}: ambiguous staged symbol text {symbol['symbol']}")
                if symbol["stage"] == "processed" and symbol["role"] not in window_roles:
                    errors.append(
                        f"{label}: processed symbol has no declared window {symbol['role']}"
                    )
            if symbol.get("role") is not None and symbol["role"] not in role_names:
                errors.append(f"{label}: undeclared symbol role {symbol['role']}")
            if symbol.get("parameter") is not None and symbol["parameter"] not in parameter_names:
                errors.append(f"{label}: undeclared symbol parameter {symbol['parameter']}")
        for stage in card["pipeline"].values():
            for field, value in stage.items():
                if (
                    field.endswith("Parameter")
                    and value is not None
                    and value not in parameter_names
                ):
                    errors.append(f"{label}: undeclared pipeline parameter {value}")
                if field.endswith("Role") and value not in role_names:
                    errors.append(f"{label}: undeclared pipeline role {value}")
                if (
                    field == "roles"
                    and isinstance(value, list)
                    and not set(value).issubset(role_names)
                ):
                    errors.append(f"{label}: undeclared pipeline smoothing roles")
        state_gate = card["pipeline"].get("operatingStateGate")
        required_roles = {item["name"]: item for item in card["roles"]["required"]}
        if state_gate:
            gate_role = state_gate["role"]
            if gate_role not in required_roles:
                errors.append(f"{label}: operatingStateGate role must be required")
            elif required_roles[gate_role].get("allowedValues") != [1, 2, 3, 4, 5]:
                errors.append(f"{label}: operatingStateGate role must declare domain 1..5")
            if set(map(str, state_gate["allowedStates"])) != set(
                card["applicability"]["operatingStates"]
            ):
                errors.append(
                    f"{label}: operatingStateGate differs from applicability operatingStates"
                )
        if "windows" in card["pipeline"].get("smoothing", {}):
            windows = card["pipeline"]["smoothing"]["windows"]
            window_roles = [item["role"] for item in windows]
            if len(window_roles) != len(set(window_roles)):
                errors.append(f"{label}: duplicate independent smoothing roles")
            for window in windows:
                if window["role"] not in required_roles:
                    errors.append(f"{label}: undeclared pipeline smoothing role {window['role']}")
                parameter = next(
                    (p for p in card["parameters"] if p["name"] == window["secondsParameter"]), None
                )
                if parameter is None:
                    errors.append(
                        f"{label}: undeclared pipeline parameter {window['secondsParameter']}"
                    )
                elif parameter["unit"] != "s" or parameter["min"] < 0:
                    errors.append(
                        f"{label}: smoothing window parameter must be nonnegative seconds"
                    )
        kinds, case_ids = set(), set()
        for case_path in sorted((path.parent / "vectors").glob("*/case.json")):
            case = json.loads(case_path.read_text())
            expected = json.loads((case_path.parent / "expected.json").read_text())
            before = len(errors)
            vpacc = "vpacc" in card["pipeline"]
            screening = "sourceScreening" in card["pipeline"]
            selected_case_validator = (
                validator("source-screening-case.schema.json", root)
                if screening
                else (validator("vpacc-vector-case.schema.json", root) if vpacc else case_validator)
            )
            selected_expected_validator = (
                validator("source-screening-expected.schema.json", root)
                if screening
                else (
                    validator("vpacc-vector-expected.schema.json", root)
                    if vpacc
                    else expected_validator
                )
            )
            schema_errors(selected_case_validator, case, str(case_path.relative_to(root)))
            schema_errors(selected_expected_validator, expected, str(case_path.relative_to(root)))
            if len(errors) > before:
                continue
            if case["basis"]["kind"] != "regression":
                kinds.add(case["kind"])
            if case["basis"]["source"] is not None and case["basis"]["source"] not in sources:
                errors.append(f"{case_path}: unknown vector basis source")
            from scripts.apar_profiles import validate_case_binding

            errors.extend(
                f"{case_path}: APAR binding: {e}" for e in validate_case_binding(card, case)
            )
            if vpacc:
                from scripts.vpacc_fixture import load_fixture

                try:
                    fieldnames, vpacc_rows = load_fixture(case_path)
                    refusal = fixture_admission(card, case, fieldnames, vpacc_rows, root)
                except ValueError as failure:
                    errors.append(f"{case_path}: invalid VPACC fixture: {failure}")
                    continue
                if "error" in expected:
                    if refusal != expected["error"]["code"]:
                        errors.append(f"{case_path}: VPACC refusal does not match structural input")
                elif refusal:
                    errors.append(f"{case_path}: unexpected VPACC admission refusal {refusal}")
                if case["id"] in case_ids or case["id"] != case_path.parent.name:
                    errors.append(f"{case_path}: invalid/duplicate VPACC vector identity")
                case_ids.add(case["id"])
                if "error" in expected:
                    continue
                if expected.get("policyId") != card["pipeline"]["vpacc"]["policyId"]:
                    errors.append(f"{case_path}: VPACC expected policy identity differs")
                for values in expected["diagnostics"].values():
                    if len(values) != len(vpacc_rows):
                        errors.append(f"{case_path}: VPACC diagnostic length differs from input")
            summary = expected["summary"]
            source_profile = card["pipeline"].get("profile") or card["pipeline"].get(
                "sourceScreening"
            )
            if source_profile:
                if expected.get("profileId") != source_profile["id"]:
                    errors.append(f"{case_path}: expected source profile does not match card")
                if summary["faultSeconds"] > summary["coveredSeconds"]:
                    errors.append(f"{case_path}: source fault duration exceeds held coverage")
            else:
                if "profileId" in expected:
                    errors.append(
                        f"{case_path}: canonical card cannot use source-profile expected output"
                    )
                if (
                    not summary["faultSeconds"]
                    <= summary["coveredSeconds"]
                    <= summary["activeSeconds"]
                ):
                    errors.append(f"{case_path}: fault/covered/active durations violate ordering")
            if any(
                confirmed is True and raw is not True
                for raw, confirmed in zip(expected["raw"], expected["confirmed"])
            ):
                errors.append(f"{case_path}: confirmed true requires raw true")
            if case["id"] in case_ids and not vpacc:
                errors.append(f"{label}: duplicate vector id {case['id']}")
            case_ids.add(case["id"])
            if case["id"] != case_path.parent.name:
                errors.append(f"{case_path}: case id does not match directory")
            with (case_path.parent / "input.csv").open() as stream:
                reader = csv.DictReader(stream)
                rows = list(reader)
                required = {r["name"] for r in card["roles"]["required"]}
                if not required.issubset(reader.fieldnames or []):
                    errors.append(f"{case_path}: required CSV role columns missing")
            if screening:
                errors.extend(
                    f"{case_path}: screening: {e}"
                    for e in validate_screening_case(
                        card, case, expected, reader.fieldnames or [], rows, root
                    )
                )
            if len(expected["raw"]) != len(rows) or len(expected["confirmed"]) != len(rows):
                errors.append(f"{case_path}: expected series lengths differ from input")
            parameters = {p["name"]: p for p in card["parameters"]}
            for key, value in case["params"].items():
                if key not in parameters:
                    errors.append(f"{case_path}: unknown parameter override {key}")
                elif not parameters[key]["min"] <= value <= parameters[key]["max"]:
                    errors.append(f"{case_path}: parameter override {key} outside bounds")
        missing = MINIMUM_KINDS - kinds
        if missing:
            errors.append(f"{label}: missing vector kinds {sorted(missing)}")
        if card["workedExample"] not in case_ids:
            errors.append(f"{label}: workedExample does not resolve")
    if vpacc_definitions:
        from scripts.vpacc_projection import validate_projection

        try:
            _, vpacc_errors = validate_admission_controls(root)
            errors.extend(vpacc_errors)
            errors.extend(validate_projection(root))
        except (OSError, ValueError, KeyError) as error:
            errors.append(f"VPACC custody witnesses unavailable or invalid: {error}")
    if (root / "classifiers/unitary").exists():
        errors.extend(validate_shared_clock(root))
    if verified_claims:
        from conformance.build_matrix import build_matrix, load_reports

        try:
            reports = load_reports(sorted((root / "conformance/results").glob("*.json")), root=root)
            matrix = build_matrix(reports, root=root)
            by_id = {row["id"]: row for row in matrix["rules"]}
            for rule_id in verified_claims:
                passing = sum(
                    cell["status"] == "verified" for cell in by_id[rule_id]["languages"].values()
                )
                if passing < 2:
                    errors.append(
                        f"{rule_id}: verified card requires at least two fresh passing native language cells; got {passing}"
                    )
        except (ValueError, KeyError, OSError, jsonschema.ValidationError) as error:
            errors.append(f"Verified-card evidence invalid: {error}")
    return checked_cards, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--change-plan", type=Path)
    args = parser.parse_args()
    import os

    selected = None
    plan_path = args.change_plan or (
        Path(os.environ["OBA_CARD_CHANGE_PLAN"])
        if os.getenv("OBA_CARD_CHANGE_PLAN") and args.root.resolve() == ROOT.resolve()
        else None
    )
    if plan_path:
        plan = json.loads(plan_path.read_bytes())
        if not plan["full"]:
            selected = set(plan["validationRules"])
    cards, errors = validate(args.root, selected_rules=selected)
    print("\n".join(errors) if errors else f"{len(cards)} cards and all vector fixtures valid")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
