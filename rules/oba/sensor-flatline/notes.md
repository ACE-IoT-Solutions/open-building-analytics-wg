# Sensor value remains unchanged

Status: reviewed (independent agent source/content review, 2026-12-13). Educational screening reference, not commissioned controls or a compliance claim.

## What this detects

This rule finds an input that has stopped changing while the monitored equipment is running. It is an educational normalized-signal example, not a universal test of sensor health.

Frozen telemetry can hide a changing physical process. A constant reading may also be correct, so this screen prompts a telemetry and operating-context check rather than proving sensor failure.

## Applicability and inputs

Use only as a normalized educational example for one measured signal while its associated equipment has running proof. The supplied signal is dimensionless; before site use, select a physical role, unit and resolution and author corresponding cases. No optional input is inferred.

| Required role | Unit |
| --- | --- |
| `sensor_value` | 1 |
| `supply_fan_operating_status` | 1 |

All inputs use the canonical units shown. Empty/nonfinite values are unknown. A known-off fan makes the row inactive; unknown run proof cannot be replaced by a high fan command. Neither case supplies healthy predicate evidence.

## Equation and boundaries

`\max_{[t-W,t)}x-\min_{[t-W,t)}x\le\epsilon_x`

The range is maximum minus minimum over the trailing held-forward interval [t−W, t). A value exactly at t has not occupied any time yet and does not change that range until a later sample arrives. The raw predicate is range ≤ tolerance; equality is intentionally included.

A genuinely steady controlled process can remain flat. Change-of-value reporting, quantization and missing telemetry can look similar. Unknown or incomplete window evidence never becomes a pass. The same fan-status run gate is used only to give this slice one consistent equipment context; it is not a universal requirement for checking every sensor.

| Symbol | Meaning | Unit |
| --- | --- | --- |
| `x` | sensor_value, a normalized dimensionless educational signal | 1 |
| `t` | Current UTC elapsed time | s |
| `W` | windowSeconds trailing interval width | s |
| `\epsilon_x` | rangeTolerance maximum flat range | 1 |

## Parameters and timing

Defaults and allowed API ranges below come from the card. A range is an API validation bound, not a standard-prescribed tuning range. Durations use elapsed UTC seconds.

| Parameter | Default | Allowed range | Unit | Default witness |
| --- | ---: | --- | --- | --- |
| `windowSeconds` | 300 | 1–86400 | s | `oba-original` |
| `rangeTolerance` | 0 | 0–1000 | 1 | `oba-original` |
| `confirmationSeconds` | 300 | 0–86400 | s | `oba-original` |
| `holdoffSeconds` | 0 | 0–86400 | s | `oba-original` |
| `maxGapSeconds` | 3600 | 1–86400 | s | `oba-original` |
| `coverageFloor` | 0 | 0–1 | 1 | `oba-original` |

Run proof precedes startup holdoff, window processing, predicate and confirmation. Startup holdoff defaults to zero. This original sensor rule has no zone-group mode or commissioning stage. A gap longer than maxGapSeconds contributes no active, covered or fault interval. Only confirmed intervals after the confirmation delay count. The final sample has zero forward duration.

The default-timing vector holds 10 throughout. The 300 s observation window first completes at 300 s; range 10−10=0≤0. With 300 s confirmation, the fault begins at 600 s. The final timestamp is 750 s, so fault time is 150 s and known predicate time is 450 s.

## Worked example: fault

These expectations are hand-derived; no implementation produced the expected arrays. Timing parameters are shortened in this example to show each stage with a few rows. The separate default-timing case exercises card defaults.

Full window first at 120; every held value 10 so range 0<=0. Confirmation 60 reaches 180. Fault 180..300=120 s, coverage 120..300=180 s.

Parameter overrides: `{"confirmationSeconds": 60, "windowSeconds": 120}`.

| UTC timestamp | Inputs | Raw | Confirmed |
|---|---|---|---|
| 2026-01-01T00:00:00Z | sensor_value=10, supply_fan_operating_status=1 | unknown | unknown |
| 2026-01-01T00:01:00Z | sensor_value=10, supply_fan_operating_status=1 | unknown | unknown |
| 2026-01-01T00:02:00Z | sensor_value=10, supply_fan_operating_status=1 | true | false |
| 2026-01-01T00:03:00Z | sensor_value=10, supply_fan_operating_status=1 | true | true |
| 2026-01-01T00:04:00Z | sensor_value=10, supply_fan_operating_status=1 | true | true |
| 2026-01-01T00:05:00Z | sensor_value=10, supply_fan_operating_status=1 | true | true |

Expected summary: `{"activeSeconds": 300, "coveredSeconds": 180, "faultSeconds": 120, "reason": null, "status": "fault"}`.

## Schematics, logic and timing

The highlighted sensor symbol is an abstract signal location in the AHU teaching schematic. It does not imply that the dimensionless signal is a pressure sensor, or that a particular physical installation has been selected.

The logic diagram is generated from this card’s expression tree; it shows the predicate separately from the gate/window/confirmation pipeline. Timing arrays come from the worked vector above. Grey/unknown means insufficient evidence, not false. Startup holdoff is zero in this example; the holdoff-missing vector on FC1 separately exercises nonzero startup suppression.

## Likely causes and next checks

- Frozen telemetry.
- Disconnected or failed sensor.
- A genuinely steady process.

1. Check whether the point is a measurement rather than a fixed setpoint or command.
2. Compare the trend with local display or independent measurement and verify that new samples are actually arriving.
3. Check normal stable-operation periods, sensor resolution and change-of-value reporting before choosing the window and tolerance.

## False positives and tuning

- A stable process is a normal source of flat data.
- Quantization can hide small changes; choose the tolerance in the declared signal unit.
- This original normalized example must be given a physical role and unit before site use.

Before changing thresholds, inspect units, timestamps, point bindings and an independently understood healthy period. A longer confirmation delay rejects brief events and can hide intermittent problems. Increasing an allowed error or range makes the screen less sensitive.

## Variants

[openfdd.sv-flatline: pinned upstream implementation](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/sql/fdd/postgres/rules/sv_flatline.sql). This external variant is not yet a delivered card in this catalog.

- This card is one normalized educational signal with a 300 s default window and zero range allowance; pinned Open-FDD examines named temperature/humidity roles with a 3600 s default window.
- Pinned Open-FDD temperature flatline tolerance defaults to 0.055556 degC; this dimensionless zero tolerance has no temperature-unit equivalence.
- This card excludes the current zero-duration reading from the held-forward range and treats incomplete window evidence as unknown; shared conformance is not claimed for the upstream variant.

No equivalent open-control-library rule has been reviewed for this slice. The crosswalk leaves that mapping empty rather than implying equivalence.

## Provenance and implementation status

- `oba-original`: spec/semantics.md; trailing-range original example (oba-original).
- `openfdd-5.1.0`: sql/fdd/postgres/rules/sv_flatline.sql and registry SV-FLATLINE at pinned commit; comparison only, not semantic equivalence (open-source-code).

This rule and its normalized synthetic examples are OBA originals. The upstream comparison supplies context and does not redefine this card’s physical meaning or units.

Original explanatory prose and independently authored logic. No ASHRAE table or clause text reproduced. Independent agent review recorded in the card.

Python, Rust and SQL implementations are present. Read the generated conformance matrix for the current corpus-bound verdict; a source path alone is not conformance evidence. R, Axon and CDL are not implemented at M1.

All downloadable cases live under vectors/ as input.csv, case.json and expected.json. Their case metadata states hand-derived arithmetic; no evaluator generated the expected values. A measured LBNL dataset illustration is a later catalog deliverable, not ground truth for the predicate.

Review scope: Codex agent /root/sources independently checked public-source locators, parameter defaults, predicate math/types, mode/test timing, coverage-floor boundary arithmetic and final worked examples on 2026-12-13. This is agent review, not human or full licensed-guideline approval. Vector verification remains a separate current-report claim.
