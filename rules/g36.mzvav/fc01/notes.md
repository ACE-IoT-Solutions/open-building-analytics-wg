# Duct pressure below target at full fan command

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

Status: reviewed (independent agent source/content review, 2026-12-13). Educational screening reference, not commissioned controls or a compliance claim.

## What this detects

The fan is being asked to work near its maximum, but measured duct pressure remains below target. Check pressure sensing and air distribution before changing the pressure target.

Persistent low duct pressure can leave terminals short of requested airflow. This screen directs a pressure, fan and air-path investigation; it does not identify a failed component or quantify savings.

## Applicability and inputs

Use on a running multi-zone VAV air handler with a duct pressure measurement, the effective pressure target and the fan speed command. The command and pressure are distinct signals: command is controller intent, not measured rotation or airflow. The fan run-status input is required and authoritative. No optional input is inferred.

| Required role | Unit |
| --- | --- |
| `discharge_air_static_pressure` | Pa |
| `discharge_air_static_pressure_setpoint` | Pa |
| `supply_fan_speed_command` | % |
| `supply_fan_operating_status` | 1 |
| `zone_group_mode_last_changed_at` | s |

All inputs use the canonical units shown. Empty/nonfinite values are unknown. A known-off fan makes the row inactive; unknown run proof cannot be replaced by a high fan command. Neither case supplies healthy predicate evidence.

## Equation and boundaries

`\bar p_d < p_{sp}-\epsilon_p\quad\land\quad u_f\ge u_{full}-\epsilon_u`

Pressure must be strictly below the current target minus the allowance. The fan command must be at or above the nominal full-load threshold minus the fan allowance. With defaults, the fan boundary is 99−5=94%, not 95%; equality at 94% qualifies, while pressure equality at target−25 Pa does not fault.

Only measured pressure is averaged. The target and fan command remain current. This lets a moving target create a transient deviation; do not interpret it as a fan failure without checking operating conditions. A complete 300 s measurement window is required before raw can become known. The source suggests one-minute sampling, whereas these educational vectors may use a different interval to keep the arithmetic visible.

| Symbol | Meaning | Unit |
| --- | --- | --- |
| `\bar p_d` | Trailing time-weighted discharge pressure; discharge_air_static_pressure after smoothing | Pa |
| `p_{sp}` | Current discharge_air_static_pressure_setpoint | Pa |
| `\epsilon_p` | pressureError allowance | Pa |
| `u_f` | Current supply_fan_speed_command | % |
| `u_{full}` | fullLoadThreshold nominal full command | % |
| `\epsilon_u` | fanSpeedError allowance in percentage points | % |

## Parameters and timing

Defaults and allowed API ranges below come from the card. A range is an API validation bound, not a standard-prescribed tuning range. Durations use elapsed UTC seconds.

| Parameter | Default | Allowed range | Unit | Default witness |
| --- | ---: | --- | --- | --- |
| `pressureError` | 25 | 0–1000 | Pa | `g36-2018-u` |
| `fullLoadThreshold` | 99 | 0–100 | % | `g36-2018-u` |
| `fanSpeedError` | 5 | 0–100 | % | `g36-2018-u` |
| `smoothingSeconds` | 300 | 0–86400 | s | `g36-2018-u` |
| `confirmationSeconds` | 1800 | 0–86400 | s | `g36-2018-u` |
| `holdoffSeconds` | 0 | 0–86400 | s | `oba-original` |
| `maxGapSeconds` | 3600 | 1–86400 | s | `oba-original` |
| `coverageFloor` | 0 | 0–1 | 1 | `oba-original` |
| `modeDelaySeconds` | 1800 | 0–86400 | s | `g36-2018-u` |
| `testModeStartedAt` | -1 | -1–4102444800 | s | `oba-original` |
| `testModeDurationSeconds` | 7200 | 1–7200 | s | `g36-2018-u` |

Run proof precedes startup holdoff and window processing. The separate zone-group-mode stage suppresses raw evaluation while the most recent actual mode change is younger than modeDelaySeconds. Complete window history continues to accumulate during this suppression, but confirmation is cleared. The supplied zone_group_mode_last_changed_at is the latest Unix UTC timestamp across **all** served zone groups, not a timestamp inferred from each AHU operating-state transition. Missing, nonfinite or future change timestamps are unknown evidence; invalid original observations stay unknown when held forward.

A testModeStartedAt of −1 disables commissioning test mode. A nonnegative start enables it on [start, start+duration), with testModeDurationSeconds defaulting to 7200 and capped at 7200. Active test mode bypasses only zone-group-mode suppression and confirmation delay. It does not bypass fan proof, missing inputs, complete windows, startup holdoff or gap/coverage rules. The raw-true streak and historical mode-change time are preserved: expiry restores the normal mode/confirmation tests using that history rather than inventing a fresh start.

Known test starts, test expiries and zone-group suppression expiries inside a covered held interval are evaluated at their exact timestamps, even when no new measurement arrives. The expanded timeline drives duration totals and timing bands; ordinary per-sample series retain only original observations. No such events are synthesized across a gap longer than maxGapSeconds. Ordinary confirmation deadlines alone do not create an evaluation event. Only intervals whose confirmed outcome is true count toward fault time. The final sample has zero forward duration.

With constant 200 Pa pressure, 250 Pa target and 100% command, the default mean first exists at 300 s. The predicate is true because 200<250−25 and 100≥94. Confirmation starts at 300 s and reaches 1800 s elapsed at 2100 s. In default-timing, the final timestamp is 2400 s, so fault time is 2400−2100=300 s; covered time is 2400−300=2100 s.

## Worked example: fault

These expectations are hand-derived; no implementation produced the expected arrays. Timing parameters are shortened in this example to show each stage with a few rows. The separate default-timing case exercises card defaults.

200<225 and 100>=99-5=94. Raw begins t=0; delay 120 confirms t=120. Only [120, 180) is confirmed: 60 s.

The zone-group mode-change timestamp is 0 (historical Unix UTC) in every row of this short worked example, so the default mode delay has already expired. Test mode is disabled.

Parameter overrides: `{"confirmationSeconds": 120, "smoothingSeconds": 0}`.

| UTC timestamp | Inputs | Raw | Confirmed |
|---|---|---|---|
| 2026-01-01T00:00:00Z | discharge_air_static_pressure=200, discharge_air_static_pressure_setpoint=250, supply_fan_speed_command=100, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | discharge_air_static_pressure=200, discharge_air_static_pressure_setpoint=250, supply_fan_speed_command=100, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | discharge_air_static_pressure=200, discharge_air_static_pressure_setpoint=250, supply_fan_speed_command=100, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | discharge_air_static_pressure=200, discharge_air_static_pressure_setpoint=250, supply_fan_speed_command=100, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | true |

Expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.

## Schematics, logic and timing

The highlighted duct pressure tap is downstream of the supply fan; its target is controller information, not another physical sensor. Fan command and run proof are attached to the fan. The damper/filter/coil drawing supplies physical context and adds no extra required signals.

The logic diagram is generated from this card’s expression tree; it shows the predicate separately from the gate/window/confirmation pipeline. Timing arrays come from the worked vector above. Grey/unknown means insufficient evidence, not false. Startup holdoff is zero in this example; the holdoff-missing vector on FC1 separately exercises nonzero startup suppression.

## Likely causes and next checks

- Air path restriction or leakage.
- Fan capacity or drive problem.
- Pressure measurement or setpoint error.

1. Compare the duct pressure reading with an independent instrument and verify its units and measurement location.
2. Compare drive speed feedback with its command; inspect belt, rotation, fan and damper operation.
3. Inspect duct leakage and terminal demand before increasing the pressure target.

## False positives and tuning

- A fan command is not proof of delivered fan speed.
- A moving pressure setpoint can make this screening test transient.
- The aggregate mode-change timestamp must cover every served zone group; incomplete bindings can hide a recent change.

Before changing thresholds, inspect units, timestamps, point bindings and an independently understood healthy period. A longer confirmation delay rejects brief events and can hide intermittent problems. Increasing an allowed error or range makes the screen less sensitive.

## Variants

[openfdd.fc1: pinned upstream implementation](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/sql/fdd/postgres/rules/fc1_duct_static_low.sql). This external variant is not yet a delivered card in this catalog.

- This card uses a five-minute trailing pressure mean; pinned Open-FDD compares the current pressure sample.
- This card uses pressure allowance 25 Pa and fan threshold 99-5=94%; pinned Open-FDD uses 29.8608 Pa and 100-13=87%.
- This card defaults to 1800 s confirmation; pinned Open-FDD FC1 uses 300 s and additional upstream run-proof/operational gates.

No equivalent open-control-library rule has been reviewed for this slice. The crosswalk leaves that mapping empty rather than implying equivalence.

## Provenance and implementation status

- `g36-2018-u`: §5.16.14.6; Tables 5.16.14.7–8; amended §5.16.14.11(b), .14 and .15 for mode suppression, persistence and bounded test mode (public-addendum).
- `openfdd-5.1.0`: docs/rules/defaults-g 36.md; registry FC1/FC4 and corresponding rule_math_a/b/c entries at pinned commit; representative source, variants retained (open-source-code).
- `lbnl-buildings-13.0.1`: MultiZone/VAV/Controller.mo, SetPoints/SupplyFan.mo; CDL Reals/MovingAverage.mo and Logical/TrueDelay.mo; structure/operator witness, not an FC predicate (open-source-code).
- `oba-original`: spec/semantics.md; held-forward intervals, complete-window coverage, missing-data resets and zero startup holdoff are explicit educational choices (oba-original).

Public addenda support selected G36 locators and defaults. Open-FDD is an accepted representative implementation witness; LBNL Buildings is structural/operator context and is not an FC1/FC4 predicate oracle. The card records this public-source basis and its declared variant semantics.

Original explanatory prose and independently authored logic. Public addendum plus accepted representative Open-FDD source; LBNL source supplies control/operator context. No ASHRAE table or clause text reproduced.

Python, Rust and SQL implementations are present. Read the generated conformance matrix for the current corpus-bound verdict; a source path alone is not conformance evidence. R, Axon and CDL are not implemented at M1.

All downloadable cases live under vectors/ as input.csv, case.json and expected.json. Their case metadata states hand-derived arithmetic; no evaluator generated the expected values. A measured LBNL dataset illustration is a later catalog deliverable, not ground truth for the predicate.

## Mode and commissioning examples

The additional mode-boundary/mode-event cases exercise a recent zone-group mode change and its suppression boundary. The test-expiry cases exercise immediate confirmation during test mode and restoration of normal timing. Sparse-start/expiry cases deliberately place a control event between measurements; their duration totals follow the expanded event timeline, not a rectangular extension of the last original output. The no-timer-events-across-gap case verifies that an excessive observation gap remains unknown. Each case.json contains the hand-derived interval arithmetic.

Review scope: Codex agent /root/sources independently checked public-source locators, parameter defaults, predicate math/types, mode/test timing, coverage-floor boundary arithmetic and final worked examples on 2026-12-13. This is agent review, not human or full licensed-guideline approval. Vector verification remains a separate current-report claim.
