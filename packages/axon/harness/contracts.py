"""Independent literal stage examples and native API errors, executed in the compiled Xeto lib."""

import argparse
import json
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from packages.axon.harness.run import (
    ARTIFACTS,
    REPOSITORY,
    config,
    execute_script,
    parameters,
    parse_output,
)  # noqa: E402


def run(repository, isolated_inputs=False):
    (ARTIFACTS / "contracts.json").unlink(missing_ok=True)
    card = json.loads((repository / "rules/g36.mzvav/fc01/card.yaml").read_text())
    params = parameters(card, {"smoothingSeconds": 0, "confirmationSeconds": 0})
    cfg = config(card)
    script = """
checks: []
check: (name, actual, expected) => checks = checks.add({name: name, pass: equals(actual, expected), actual: actual, expected: expected})
throws: (f, message) => try do f(); false end catch (e) e["dis"].contains(message)
threshold: (g) => g.map((r) => r.set("raw", r["value"] > 5Pa))
g: [{ts: fromJavaMillis(0, "UTC"), value: 4Pa}, {ts: fromJavaMillis(1000, "UTC"), value: 5Pa}, {ts: fromJavaMillis(2000, "UTC"), value: 6Pa}].toGrid
check("headless-threshold", threshold(g).toRecList.map((r) => r["raw"]), [false, false, true])
hist: [{epoch: 0, value: 100Pa}, {epoch: 60, value: 200Pa}, {epoch: 120, value: 300Pa}]
check("spec-weighted-mean", obaMean(hist, 120, 120, "value"), 150Pa)
values: obaWindow([{epoch: 0, value: 2}, {epoch: 60, value: 4}, {epoch: 120, value: 999}], 120, 120, "value")
held: values[0..-2]
check("spec-range-excludes-current", held.fold(max) - held.fold(min), 2)
check("event-open-left-anchor", obaWindow([{epoch: 0, state: 1}, {epoch: 60, state: 2}, {epoch: 3600, state: 3}], 3660, 3600, "state"), [2, 3])
since: null
confirmed: []
[0, 60, 120, 180].each((t) => do
  state: obaConfirmation(since, t, true, 120)
  since = state["since"]
  confirmed = confirmed.add(state["confirmed"])
end)
check("spec-elapsed-confirmation", confirmed, [false, false, true, true])
check("window-history-bounded-anchor", obaPrune([{epoch: 0}, {epoch: 60}, {epoch: 120}, {epoch: 180}], 180, 120).map((r) => r["epoch"]), [60, 120, 180])
check("millisecond-preserved", obaSeconds(fromJavaMillis(1, "UTC")), 0.001)
ns: parseDateTime("2026-01-01T00:00:00.000001", "YYYY-MM-DD'T'hh:mm:ss.FFFFFFFFF", "UTC", true)
check("native-submillisecond-rejected", throws(() => obaSeconds(ns), "Unsupported submillisecond"), true)
check("control-submillisecond-rejected", throws(() => obaDateTime(0.000001), "Unsupported submillisecond"), true)
check("non-utc-rejected", throws(() => obaSeconds(fromJavaMillis(0, "New_York")), "must be UTC"), true)
check("native-nan-normalized", obaKnown(nan()), null)
check("native-infinity-normalized", obaKnown(posInf().as("Pa")), null)
"""
    script += "p: " + params + "\ncfg: " + cfg + "\n"
    script += """
r: {ts: fromJavaMillis(0, "UTC"), discharge_air_static_pressure: 100Pa, discharge_air_static_pressure_setpoint: 250Pa, supply_fan_speed_command: 100%, supply_fan_operating_status: 1, zone_group_mode_last_changed_at: 0sec}
good: [r].toGrid
badUnit: [r.set("discharge_air_static_pressure", 1kPa)].toGrid
check("role-canonical-unit-required", throws(() => obaFc01(badUnit, p), "Noncanonical unit"), true)
check("parameter-canonical-unit-required", throws(() => obaFc01(good, p.set("pressureError", 1kPa)), "Noncanonical parameter unit"), true)
check("parameter-bounds-required", throws(() => obaFc01(good, p.set("confirmationSeconds", -1sec)), "outside bounds"), true)
check("parameter-finite-required", throws(() => obaFc01(good, p.set("pressureError", posInf().as("Pa"))), "outside bounds"), true)
check("unknown-parameter-rejected", throws(() => obaFc01(good, p.set("other", 1)), "Unknown parameter"), true)
check("missing-column-rejected", throws(() => obaFc01([r.remove("discharge_air_static_pressure")].toGrid, p), "Missing role column"), true)
check("missing-ts-column-rejected", throws(() => obaFc01(good.removeCol("ts"), p), "Missing timestamp column"), true)
check("missing-ts-value-rejected", throws(() => obaFc01([r, r.set("ts", null)].toGrid, p), "Missing timestamp value"), true)
check("duplicate-timestamp-rejected", throws(() => obaFc01([r, r].toGrid, p), "strictly increase"), true)
empty: obaFc01(obaInputGrid([], cfg["roleUnits"].names), p)
check("empty-grid-shape", has(empty, "ts") and has(empty, "raw") and has(empty, "confirmed"), true)
check("empty-grid-summary", empty.meta["summary"]["reason"], "no_data")
unknown: obaFc01(obaInputGrid([r.set("supply_fan_operating_status", null)], cfg["roleUnits"].names), p)
check("unknown-proof-not-healthy", unknown.toRecList.map((x) => x["raw"]), [null])
negativeMode: [r.set("zone_group_mode_last_changed_at", -3600sec), r.set("zone_group_mode_last_changed_at", -3600sec).set("ts", fromJavaMillis(60000, "UTC"))].toGrid
negativeOutput: obaFc01(negativeMode, p)
check("negative-mode-history-known", negativeOutput.toRecList.map((x) => x["raw"]), [true, true])
check("negative-mode-history-duration", [negativeOutput.meta["summary"]["activeSeconds"], negativeOutput.meta["summary"]["coveredSeconds"], negativeOutput.meta["summary"]["faultSeconds"]], [60, 60, 60])
forged: cfg.remove("modeRole").set("parameterBounds", {testModeDurationSeconds: [0, 10000]})
forgedOutput: obaFc01(good, {smoothingSeconds: 0sec, confirmationSeconds: 0sec}, forged)
check("caller-config-cannot-bypass-mode", forgedOutput.toRecList.map((x) => x["raw"]), [null])
check("caller-config-cannot-widen-test-bound", throws(() => obaFc01(good, {testModeDurationSeconds: 7201sec}, forged), "outside bounds"), true)
check("gate-rewiring-override-rejected", throws(() => obaFc01(good, {modeRole: "ignored"}), "Unknown parameter"), true)
check("bounds-rewiring-override-rejected", throws(() => obaFc01(good, {parameterBounds: {testModeDurationSeconds: [0, 10000]}}), "Unknown parameter"), true)
check("test-mode-7201-rejected", throws(() => obaFc01(good, {testModeDurationSeconds: 7201sec}), "outside bounds"), true)
check("canonical-mode-gate-retained", obaFc01(good, {smoothingSeconds: 0sec, confirmationSeconds: 0sec}).toRecList.map((x) => x["raw"]), [null])
echo("OBA_BEGIN"); print(checks, {json}); echo("OBA_END")
"""
    stdout = execute_script(
        script,
        label="contracts",
        library=True,
        repository=repository,
        isolated_inputs=isolated_inputs,
    )
    records = parse_output(stdout)
    (ARTIFACTS / "contracts.json").write_text(json.dumps({"results": records}, indent=2) + "\n")
    failures = [r for r in records if not r["pass"]]
    for failure in failures:
        print(failure)
    print("Compiled-library contracts:", len(records) - len(failures), "/", len(records))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    parser.add_argument("--isolated-inputs", action="store_true")
    args = parser.parse_args()
    run(args.repository, args.isolated_inputs)
