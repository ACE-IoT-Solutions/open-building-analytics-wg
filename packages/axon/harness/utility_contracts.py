"""Independent hand-authored typed-ingress checks, executed against compiled native functions."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.run import ARTIFACTS, REPOSITORY, execute_script, parse_output  # noqa: E402
from packages.axon.harness.utilities import json_literal  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--isolated-inputs", action="store_true")
    args = parser.parse_args()
    (ARTIFACTS / "utility-contracts.json").unlink(missing_ok=True)
    script = """
checks: []
check: (name, actual, expected) => checks = checks.add({name: name, pass: equals(actual, expected)})
throws: (f, message) => try do f(); false end catch (e) e["dis"].contains(message)
r: {ts: fromJavaMillis(0, "UTC"), mixed_air_temperature: 10°C, return_air_temperature: 20°C, outdoor_air_temperature_reference: 30°C, supply_fan_operating_status: 1, zone_group_mode_last_changed_at: -3600sec}
p: {mixedAirSmoothingSeconds: 0sec, returnAirSmoothingSeconds: 0sec, outdoorAirSmoothingSeconds: 0sec, confirmationSeconds: 0sec}
check("typed-role-text-missing", obaFc02([r.set("mixed_air_temperature", "10")].toGrid, p).toRecList[0]["raw"], null)
check("typed-role-bool-missing", obaFc02([r.set("mixed_air_temperature", true)].toGrid, p).toRecList[0]["raw"], null)
check("typed-proof-bool-unknown", obaFc02([r.set("supply_fan_operating_status", true)].toGrid, p).toRecList[0]["raw"], null)
check("typed-parameter-text-rejected", throws(() => obaFc02([r].toGrid, p.set("mixedAirError", "1")), "must be numeric"), true)
check("typed-parameter-bool-rejected", throws(() => obaFc02([r].toGrid, p.set("mixedAirError", false)), "must be numeric"), true)
check("temperature-unit-mismatch-rejected", throws(() => obaFc02([r.set("mixed_air_temperature", 10K)].toGrid, p), "Noncanonical unit"), true)
binding: {contractVersion: "g36-mzvav-state-1", mode: "supplied", fanProof: {source: "status", column: "fan", threshold: 0.05}, stateColumn: "state"}
inputs: {timestamps: [0, 60], columns: {fan: [1, 1], state: [1, 1]}}
check("unknown-null-key-preserved", obaClassifyOperatingState(binding.set("unexpected", na()), inputs)["error"]["path"], "/unexpected")
check("typed-classifier-bool-state-missing", obaClassifyOperatingState(binding, inputs.set("columns", {fan: [1, 1], state: [true, false]}))["rows"].map((x) => x["reason"]), ["missing_input", "missing_input"])
check("typed-classifier-bool-timestamp-invalid", obaClassifyOperatingState(binding, inputs.set("timestamps", [true, 60]))["error"]["path"], "/rows/0")
check("all-column-lengths-before-timestamps", obaClassifyOperatingState(binding, {timestamps: [na(), 60], columns: {fan: [1, 1], state: [1, 1], extra: [0]}})["error"]["path"], "/columns/extra")
check("classifier-shape-envelope", obaClassifyOperatingState(binding, []) ["error"]["code"], "invalid_input_shape")
endpoint: {contractVersion: "g36-mzvav-state-1", mode: "derived", fanProof: {source: "status", column: "fan", threshold: 0.05}, topology: "return_fan", heatingCoil: {installed: false}, coolingCoil: {installed: false}, damperColumn: "damper", maxReturnAirPosition: {constantPercent: na()}}
check("endpoint-null-member-path", obaClassifyOperatingState(endpoint, inputs)["error"]["path"], "/maxReturnAirPosition/constantPercent")
definition: {predicate: "processed_temperature > 0", smoothedRole: "temperature", windowSeconds: 0, maxGapSeconds: 3600, confirmationSeconds: 0, coverageFloor: 0, fanProof: {source: "status", column: "fan", threshold: 0.05}}
stageInputs: {timestamps: [0, 60], columns: {fan: [1, 1], temperature: [1, 1]}}
check("stage-text-value-missing", obaEvaluateStageFixture(definition, stageInputs.set("columns", {fan: [1, 1], temperature: ["1", "1"]})).toRecList.map((x) => x["raw"]), [null, null])
check("stage-bool-value-missing", obaEvaluateStageFixture(definition, stageInputs.set("columns", {fan: [1, 1], temperature: [true, true]})).toRecList.map((x) => x["raw"]), [null, null])
check("stage-text-time-invalid", throws(() => obaEvaluateStageFixture(definition, stageInputs.set("timestamps", ["0", 60])), "finite and strictly increasing"), true)
check("stage-misaligned-extra-rejected", throws(() => obaEvaluateStageFixture(definition, stageInputs.set("columns", {fan: [1, 1], temperature: [1, 1], unused: [0]})), "column lengths"), true)
check("stage-invalid-command-threshold", throws(() => obaEvaluateStageFixture(definition.set("fanProof", {source: "command", column: "fan", threshold: 101}), stageInputs), "fan proof"), true)
check("stage-invalid-window-bool", throws(() => obaEvaluateStageFixture(definition.set("windowSeconds", true), stageInputs), "measurement window"), true)
check("stage-no-expression-evaluation", throws(() => obaEvaluateStageFixture(definition.set("predicate", "temperature > 0 OR true"), stageInputs), "Unknown fixed"), true)
check("stage-absent-gate-no-state-needed", obaEvaluateStageFixture(definition, stageInputs).toRecList.map((x) => x["raw"]), [true, true])
check("stage-explicit-null-gate-invalid", throws(() => obaEvaluateStageFixture(definition.set("allowedStates", na()), stageInputs), "allowlist"), true)
["epoch", "ts", "original"].each((name) => do
  aliasDefinition: definition.set("fanProof", {source: "status", column: name, threshold: 0.05})
  aliasInputs: {timestamps: [0, 60], columns: {temperature: [1, 1]}.set(name, [0, 0])}
  aliasResult: obaEvaluateStageFixture(aliasDefinition, aliasInputs)
  check("stage-reserved-proof-name-" + name, aliasResult.meta["summary"]["reason"] == "equipment_off" and aliasResult.toRecList.map((x) => x["raw"]) == [null, null], true)
end)
aliasStateDefinition: definition.set("fanProof", {source: "status", column: "operating_state", threshold: 0.05}).set("allowedStates", [1])
aliasStateResult: obaEvaluateStageFixture(aliasStateDefinition, {timestamps: [0, 60], columns: {temperature: [1, 1], operating_state: [0, 0]}})
check("stage-proof-state-alias-keeps-off-evidence", aliasStateResult.meta["summary"]["reason"], "equipment_off")
extraResult: obaEvaluateStageFixture(definition.set("currentRequiredRoles", ["epoch"]), {timestamps: [0, 60], columns: {fan: [1, 1], temperature: [1, 1], epoch: [na(), na()]}})
check("stage-reserved-current-role-keeps-clock-and-means", extraResult.meta["summary"]["reason"] == "no_coverage" and extraResult.meta["summary"]["activeSeconds"] == 60 and extraResult.toRecList.map((x) => x["averagedTemperature"]) == [1, 1], true)
echo("OBA_BEGIN"); print(checks, {json}); echo("OBA_END")
"""
    records = parse_output(
        execute_script(
            script,
            "utility-contracts",
            library=True,
            repository=args.repository,
            isolated_inputs=args.isolated_inputs,
        )
    )
    raw_script = "results: []\n"
    fixtures = Path(__file__).resolve().parents[1] / "tests/typed-ingress"
    definitions = []
    for path in sorted(fixtures.glob("*/input.json")):
        raw = json.loads(path.read_text())
        definitions.append(
            (path.parent.name, json.loads((path.parent / "expected.json").read_text()))
        )
        raw_script += "results = results.add(obaClassifyOperatingState("
        raw_script += json_literal(raw["binding"]) + ", " + json_literal(raw["inputs"]) + "))\n"
    raw_script += 'echo("OBA_BEGIN"); print(results, {json}); echo("OBA_END")\n'
    actuals = parse_output(
        execute_script(
            raw_script,
            "classifier-typed-contracts",
            library=True,
            repository=args.repository,
            isolated_inputs=args.isolated_inputs,
        )
    )
    for (name, expected), actual in zip(definitions, actuals, strict=True):
        if "rows" in actual:
            actual = {
                "rows": [
                    dict(
                        state=int(float(r["state"])) if r.get("state") is not None else None,
                        assessment=r["assessment"],
                        reason=r.get("reason"),
                        input=r.get("input"),
                    )
                    for r in actual["rows"]
                ]
            }
        records.append({"name": name, "pass": actual == expected, "actual": actual})
    (ARTIFACTS / "utility-contracts.json").write_text(
        json.dumps({"results": records}, indent=2) + "\n"
    )
    print("Native typed utility contracts:", sum(row["pass"] for row in records), "/", len(records))
    for row in records:
        if not row["pass"]:
            print(row)
    return int(not records or any(not row["pass"] for row in records))


if __name__ == "__main__":
    raise SystemExit(main())
