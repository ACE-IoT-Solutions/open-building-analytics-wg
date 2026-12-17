"""Structural nesting of native SQL values; no numerical postprocessing."""

from typing import Any

from .engine import rows

BASE_KEYS = {
    "mode": "mode",
    "occupied": "occupied",
    "occupancyElapsedSeconds": "occupied_elapsed",
    "modeElapsedSeconds": "mode_elapsed",
    "knownContextElapsedSeconds": "known_elapsed",
    "trueElapsedSeconds": "true_elapsed",
    "inputEligibility": "input_eligibility",
    "normalizedHeatingCommand": "normalized_h",
    "normalizedCoolingCommand": "normalized_c",
    "normalizedMixingCommand": "normalized_d",
    "unrepresentableArithmetic": "unrepresentable_arithmetic",
}
BANK_KEYS = {
    "S": "averagedSupplyAirTemperature",
    "SP": "averagedSupplyAirTemperatureSetpoint",
    "M": "averagedMixedAirTemperature",
    "R": "averagedReturnAirTemperature",
    "O": "averagedOutdoorAirTemperature",
    "h": "averagedHeatingCommand",
    "c": "averagedCoolingCommand",
    "d": "averagedMixingCommand",
}


def result(connection, rule) -> dict[str, Any]:
    observations = rows(connection, "SELECT * FROM apar_results ORDER BY source_row")
    diagnostics = rows(connection, "SELECT * FROM apar_diagnostics ORDER BY source_row")
    banks = rows(connection, "SELECT * FROM apar_banks ORDER BY source_row, symbol")
    summary = rows(connection, "SELECT * FROM apar_summary")[0]
    output_diagnostics = {
        key: [row[column] for row in diagnostics] for key, column in BASE_KEYS.items()
    }
    if rule["ruleNumber"] == 28:
        output_diagnostics["transitionCount"] = [row["transition_count"] for row in diagnostics]
    for symbol, definition in rule["operands"].items():
        if definition["stage"] in ("EWMA", "normalized-EWMA"):
            output_diagnostics[BANK_KEYS[symbol]] = [
                row["bank_value"] for row in banks if row["symbol"] == symbol
            ]
    raw = [row["raw"] for row in observations]
    confirmed = [row["confirmed"] for row in observations]
    return dict(
        raw=raw,
        confirmed=confirmed,
        diagnostics=output_diagnostics,
        timeline=dict(
            timestamps=[row["unix_seconds"] for row in observations],
            raw=raw.copy(),
            confirmed=confirmed.copy(),
        ),
        summary=dict(
            status=summary["status"],
            reason=summary["reason"],
            activeSeconds=summary["active_seconds"],
            coveredSeconds=summary["covered_seconds"],
            faultSeconds=summary["fault_seconds"],
        ),
    )
