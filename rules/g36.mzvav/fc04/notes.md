# Frequent AHU operating-state transitions

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

Status: reviewed (independent agent source/content review, 2026-12-13). Educational screening reference, not commissioned controls or a compliance claim.

## What this detects

This rule detects repeated changes between known AHU operating states. Frequent switching can indicate unstable control or noisy state determination rather than a single failed component.

Repeated mode switching can cause unstable delivered conditions and unnecessary actuator movement. The count is an investigation signal; expected load or schedule transitions may be legitimate.

## Applicability and inputs

Use on a running multi-zone VAV air handler whose operating-state classifier is supplied by the caller. Only integer state values 1, 2, 3, 4, 5 are assessed. A 0, 6 or fractional value is unknown evidence, not an extra mode to count. No optional input is inferred and this rule does not derive state from valve/damper commands.

| Required role | Unit |
| --- | --- |
| `operating_state` | 1 |
| `supply_fan_operating_status` | 1 |
| `zone_group_mode_last_changed_at` | s |

All inputs use the canonical units shown. Empty/nonfinite values are unknown. A known-off fan makes the row inactive; unknown run proof cannot be replaced by a high fan command. Neither case supplies healthy predicate evidence.

## Equation and boundaries

`N_{changes}((t-W,t])>N_{max}`

A transition is a change between consecutive complete known observations, stamped at the later timestamp. The initial observation is not a transition. At time t, count only events after t−W and up to and including t. The raw predicate is strictly count>maximum; equality at 7 transitions with the default maximum 7 is healthy evidence.

Complete state history must span the entire window. Missing/invalid state values, a fan-off/unknown gate or an excessive data gap break the counting history; the next valid window starts anew. Do not treat each AHU operating-state transition as a zone-group mode change: these are different inputs. FC4 still obeys the separate actual zone-group suppression stage. Consistent classification and a sensible interval are prerequisites.

| Symbol | Meaning | Unit |
| --- | --- | --- |
| `N_{changes}` | Number of transitions between consecutive known operating_state observations | 1 |
| `t` | Current UTC elapsed time | s |
| `W` | windowSeconds trailing interval width | s |
| `N_{max}` | maxTransitions allowed transitions before fault | 1 |

## Parameters and timing

Defaults and allowed API ranges below come from the card. A range is an API validation bound, not a standard-prescribed tuning range. Durations use elapsed UTC seconds.

| Parameter | Default | Allowed range | Unit | Default witness |
| --- | ---: | --- | --- | --- |
| `windowSeconds` | 3600 | 1–86400 | s | `g36-2018-u` |
| `maxTransitions` | 7 | 0–1000 | 1 | `g36-2018-u` |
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

The default-timing vector changes state every 300 s. At 3600 s there are 12 transitions in(0, 3600], exceeding 7. After 1800 s of continuous raw truth, confirmation begins at 5400 s. The final timestamp is 6000 s, so fault time is 600 s; known predicate time is 6000−3600=2400 s.

## Worked example: fault

These expectations are hand-derived; no implementation produced the expected arrays. Timing parameters are shortened in this example to show each stage with a few rows. The separate default-timing case exercises card defaults.

Every 30 s state changes. At 120 transitions 30, 60, 90, 120:4>2. Full window first at 120; confirmation 60 reaches 180. Fault[180, 270)=90 s; covered[120, 270)=150 s.

The zone-group mode-change timestamp is 0 (historical Unix UTC) in every row of this short worked example, so the default mode delay has already expired. Test mode is disabled.

Parameter overrides: `{"confirmationSeconds": 60, "maxTransitions": 2, "windowSeconds": 120}`.

| UTC timestamp | Inputs | Raw | Confirmed |
|---|---|---|---|
| 2026-01-01T00:00:00Z | operating_state=1, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | unknown | unknown |
| 2026-01-01T00:00:30Z | operating_state=2, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | unknown | unknown |
| 2026-01-01T00:01:00Z | operating_state=1, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | unknown | unknown |
| 2026-01-01T00:01:30Z | operating_state=2, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | unknown | unknown |
| 2026-01-01T00:02:00Z | operating_state=1, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:30Z | operating_state=2, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:03:00Z | operating_state=1, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:30Z | operating_state=2, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:04:00Z | operating_state=1, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:04:30Z | operating_state=2, supply_fan_operating_status=1, zone_group_mode_last_changed_at=0 | true | true |

Expected summary: `{"activeSeconds": 270, "coveredSeconds": 150, "faultSeconds": 90, "reason": null, "status": "fault"}`.

## Schematics, logic and timing

Operating state is controller information, drawn near the controller rather than as a temperature sensor in the duct. Fan status is the independent run gate. The base AHU drawing supplies context; the rule does not require the depicted coil, filter or damper signals individually.

The logic diagram is generated from this card’s expression tree; it shows the predicate separately from the gate/window/confirmation pipeline. Timing arrays come from the worked vector above. Grey/unknown means insufficient evidence, not false. Startup holdoff is zero in this example; the holdoff-missing vector on FC1 separately exercises nonzero startup suppression.

## Likely causes and next checks

- State-classification noise.
- Control loops cycling around a boundary.
- Changing load or conflicting commands.

1. Trend the valve and damper commands used to classify state and verify that the same classifier is used throughout the period.
2. Check whether reported transitions coincide with real load, schedule or occupancy changes.
3. Inspect interacting control loops, deadbands and sensor noise before increasing the permitted transition count.

## False positives and tuning

- Normal changes in weather or occupancy can create transitions.
- State values must be derived consistently; no state inference occurs inside this rule.
- The trailing-hour count differs from Open-FDD clock-hour grouping; this is a declared variant.

Before changing thresholds, inspect units, timestamps, point bindings and an independently understood healthy period. A longer confirmation delay rejects brief events and can hide intermittent problems. Increasing an allowed error or range makes the screen less sensitive.

## Variants

[openfdd.fc4: pinned upstream implementation](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/sql/fdd/postgres/rules/fc4_os_hunting.sql). This external variant is not yet a delivered card in this catalog.

- This card counts all state transitions in a trailing 3600 s window; pinned Open-FDD counts entries into each classified state by clock hour and uses the maximum per-state count.
- This card receives validated state 1–5; upstream derives four running states from damper/heating/cooling commands and applies upstream run-proof/mode gates.
- The default allowed count is 7 here versus 5 upstream. Confirmation is 1800 s here versus 3600 s upstream. The resulting verdicts are intentionally different.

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
