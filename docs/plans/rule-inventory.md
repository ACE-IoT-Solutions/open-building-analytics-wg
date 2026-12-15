# Rule inventory

As of 2026-12-12. The rules this project intends to describe and implement, by source. This is a
planning list; once cards exist, `rules/index.yaml` is authoritative and this file is checked
against it. Equations are deliberately not repeated here: each entry points to where the definition
lives. Roadmap: [README.md](README.md). Content plan: [02-rule-catalog.md](02-rule-catalog.md).

| Family | Rules | Milestone | Definition source |
|---|---|---|---|
| `g36.mzvav` | 15 | M1–M2 | ASHRAE Guideline 36, multi-zone VAV AHU fault conditions |
| `openfdd` | 89 | M4 | Open-FDD 5.1.0, `sql/fdd/registry.yaml` at commit `16b34032` |
| `apar` | 28 | M5 | NISTIR 6964 Table 3.1 |
| `vpacc` | 3 | M5 | NISTIR 6964 section 4 |
| `aircx` | 17 | M5 | PNNL-27338 |
| `g36.fcu` | 5 | M5 | Guideline 36-2024 Addendum e |
| `g36.szvav` | 14 | M5 | Guideline 36 single-zone VAV AHU fault conditions; Addendum p to 2021 |
| `oba` | up to 17 legacy, plus additions | M5 | This working group |

Total planned: about 175 cards before de-duplication through the crosswalk (C9).

## Guideline 36 multi-zone AHU (`g36.mzvav.fc01` … `fc15`)

Titles are our own short descriptions. Section numbers, operating-state applicability and published
defaults are to be confirmed in package C0.

| Id | What it detects | Open-FDD variant |
|---|---|---|
| fc01 | Duct static pressure below setpoint with the fan at full speed | `openfdd.fc1` |
| fc02 | Mixed-air temperature below both return and outdoor air | `openfdd.fc2` |
| fc03 | Mixed-air temperature above both return and outdoor air | `openfdd.fc3` |
| fc04 | Too many operating-state changes (hunting) | `openfdd.fc4` |
| fc05 | Supply air colder than mixed air while heating | `openfdd.fc5` |
| fc06 | Outdoor-air fraction from temperatures disagrees with the design minimum | `openfdd.fc6` |
| fc07 | Supply air below setpoint with heating at full output | `openfdd.fc7` |
| fc08 | Supply and mixed air disagree while economizing without mechanical cooling | `openfdd.fc8` |
| fc09 | Outdoor air too warm for the supply setpoint while economizing only | `openfdd.fc9` |
| fc10 | Mixed and outdoor air disagree at 100 % outdoor air | `openfdd.fc10` |
| fc11 | Outdoor air too cold for mechanical cooling at 100 % outdoor air | `openfdd.fc11` |
| fc12 | Supply air warmer than mixed air while cooling | `openfdd.fc12` |
| fc13 | Supply air above setpoint with cooling at full output | `openfdd.fc13-sat-high` |
| fc14 | Temperature drop across the cooling coil while it is inactive | `openfdd.fc14` |
| fc15 | Temperature rise across the heating coil while it is inactive | `openfdd.fc15` |

Existing Rust implementation to compare or port: `../ace-s223-explorer/crates/s223-fdd/src/guideline36/`.

## Open-FDD 5.1.0 (`openfdd.*`, 89 rules)

Source of truth: upstream `sql/fdd/registry.yaml`; math in `open_fdd/notebook/rule_math_{a,b,c}.py`;
SQL in `sql/fdd/postgres/rules/`; pandas in `open_fdd/rules/cookbook_catalog.py`. Ids below are
upstream's, lower-cased in our scheme.

| Group | Count | Upstream ids |
|---|---|---|
| G36 AHU fault conditions | 15 | FC1, FC2, FC3, FC4, FC5, FC6, FC7, FC8, FC9, FC10, FC11, FC12, FC13-SAT-HIGH, FC14, FC15 |
| AHU general | 8 | AHU-DUCTHI, AHU-SATDEV, AHU-SIMUL, CMD-1, COIL-PERF, FILTER-LOAD, RESET-1, TRIM-1 |
| Economizer and outdoor air | 10 | ECON-1, ECON-2, ECON-3, ECON-4, ECON-5, ECON-6, ECON-7, OA-1, DMP-1, MECH-OAT-1 |
| Valves and cross-sensor | 4 | VLV-1, XS-MIX, XS-COPY, XS-CLIP |
| Schedule and runtime | 4 | SCHED-1, SCHED-247, SCHED-MOTOR-OFFHRS, SHORT-CYCLE |
| VAV terminals | 10 | VAV-1, VAV-2, VAV-3, VAV-4, VAV-5, VAV-6, VAV-7, VAV-AHU-LEAVE, VAV-REHEAT, VAV-REHEAT-LEAK |
| Zone | 3 | ZONE-CO2-HI, ZONE-RH, ZONE-TEMP-SP |
| Fan-coil and zone equipment | 9 | FCU-CLG-COIL, FCU-HTG-COIL, FCU-VALVE-PASS-HTG, FCU-VALVE-PASS-CLG, FCU-DAMPER-POS, FCU-CO2-DAMPER, FCU-DEADBAND, FCU-MODE-CYCLE, FCU-SENSOR-NULL |
| Chilled water | 6 | CHW-1, CHW-2, CHW-3, CHW-4, CHW-NOLOAD-1, TRIM-4 |
| Condenser water and tower | 3 | CW-OPT-1, CW-APR-1, CW-FAN-1 |
| Hot water and heat pump | 3 | TRIM-3, HW-OAT-1, HP-1 |
| Sensor validation | 5 | SV-RANGE, SV-FLATLINE, SV-SPIKE, SV-STALE, SV-RATE |
| Control loop and weather | 3 | PID-HUNT-1, OAT-METEO, WX-1 |
| SQL-only summaries and utility | 6 | UTIL-MONTHLY, UTIL-INTERVAL, AVG-ZONE-TEMP, ZONE-COMFORT-PCT, FAULT-ELAPSED-HOURS, FAN-RUNTIME-HOURS |

Notes for implementers:

- Six rules have no pandas twin (last row). Three of them are summaries, not fault rules; decide in
  C3 whether they get cards or are documented as analytics.
- Procedural rules that will not fit the S4 logic tree or CDL: FILTER-LOAD (quantile baseline per
  airflow bin), UTIL-MONTHLY, UTIL-INTERVAL, XS-CLIP, SCHED-247.
- Known upstream SQL and pandas divergence: SV-RATE. Our card specifies one behaviour and says which.
- Weather-dependent rules (ECON-3, ECON-6, ECON-7, MECH-OAT-1, HW-OAT-1, OAT-METEO, CW-*) need a
  weather input; the spec's input model must cover a sidecar series joined as-of (S3).
- VAV-AHU-LEAVE and CHW-NOLOAD-1 read values from related equipment. The spec treats these as
  ordinary role inputs supplied by the caller.

## NIST APAR (`apar.r01` … `apar.r28`)

| Mode | Rules |
|---|---|
| Heating | r01–r04 |
| Cooling with outdoor air (economizer) | r05–r07 |
| Mechanical cooling at 100 % outdoor air | r08–r14 |
| Mechanical cooling at minimum outdoor air | r15–r20 |
| Unknown occupied mode | r21–r24 |
| All occupied modes | r25–r28 |

Definitions: NISTIR 6964 Table 3.1. Encoded already in
`../ace-s223-explorer/crates/s223-fdd/src/apar/catalog.rs`. Rules 1, 2, 7, 10, 11, 16, 18, 26 and 27
need a mixed-air sensor.

## NIST VPACC (`vpacc.*`)

| Id | Monitored error |
|---|---|
| `vpacc.airflow` | Measured airflow minus airflow setpoint |
| `vpacc.zone-temperature` | Zone temperature outside the heating and cooling setpoints |
| `vpacc.reheat-differential` | Discharge minus entering air temperature with the reheat valve closed |

All three use a two-sided CUSUM, computed in occupied periods only.

## PNNL AIRCx (`aircx.*`)

| Group | Count | Diagnostics |
|---|---|---|
| Economizer | 5 | Temperature sensor fault; not economizing when it should; economizing when it should not; excess outdoor air; insufficient outdoor air |
| Airside | 7 | Low duct static; high duct static; no static pressure reset; low supply air temperature; high supply air temperature; no supply air temperature reset; unoccupied operation |
| Hot-water loop | 5 | High differential pressure; no differential pressure reset; high supply temperature; no supply temperature reset; low loop temperature difference |

Definitions and defaults: PNNL-27338. Hot-water thresholds still to be extracted (C6).

## Guideline 36 fan-coil (`g36.fcu.fc01` … `fc05`)

| Id | What it detects |
|---|---|
| fc01 | Too many operating-state changes |
| fc02 | Supply air too cold at full heating |
| fc03 | Supply air too warm at full cooling |
| fc04 | Temperature drop across the inactive cooling coil |
| fc05 | Temperature rise across the inactive heating coil |

## Legacy rules in this repo (to reconcile in C8)

| Legacy module | Likely outcome |
|---|---|
| `ahu.leaking_cooling_valve` | Superseded by `openfdd.vlv-1`, `g36.mzvav.fc14` |
| `ahu.leaking_heating_valve` | Superseded by `g36.mzvav.fc15` |
| `ahu.mat_sensor_bias` | Superseded by `g36.mzvav.fc02`, `fc03`, `openfdd.xs-mix` |
| `ahu.oa_damper_stuck_closed` | Compare with `openfdd.econ-1`, `aircx` economizer rules |
| `ahu.oa_damper_stuck_open` | Compare with `openfdd.econ-2`, `openfdd.dmp-1` |
| `ahu.clogged_filter` | Compare with `openfdd.filter-load` |
| `ahu.fan_motor_failure` | Compare with `openfdd.cmd-1` |
| `ahu.fan_belt_slippage` | Keep as `oba.ahu.fan-belt-slippage` if a cited definition is found |
| `vav.stuck_damper` | Compare with `openfdd.vav-4`, `openfdd.vav-5` |
| `vav.damper_hunting` | Compare with `openfdd.pid-hunt-1` |
| `vav.leaking_reheat_valve` | Superseded by `openfdd.vav-reheat-leak`, `vpacc.reheat-differential` |
| `vav.failed_airflow_sensor` | Compare with `openfdd.vav-5`, `vpacc.airflow` |
| `vav.zone_temp_sensor_bias` | Keep as `oba.*` or retire; needs a cited method |
| `waterside.cooling_tower_fan_failure` | Compare with `openfdd.cw-apr-1` |
| `waterside.chiller_condenser_fouling` | Keep as `oba.*` if a cited definition is found |
| `waterside.pump_cavitation` | Keep as `oba.*` if a cited definition is found |
| `waterside.boiler_short_cycling` | Compare with `openfdd.short-cycle` |

## Candidates with no card yet (C9)

Energy recovery effectiveness (the old Open-FDD FC16, dropped upstream); chiller kW per ton
degradation; evaporator and condenser approach; rogue-zone census from reset requests; optimal-start
checks; actuator command against feedback (upstream issue #2002). Each needs a cited public
definition before it is added.

## Sources reviewed but not planned as rule families

| Source | Why not a family | How it is used |
|---|---|---|
| California Title 24 JA6.3, IECC C403.5.5 economizer FDD | Requirements, not algorithms | Mapping page (C6) |
| LBNL FDD datasets | Data, not rules | Worked examples and false-positive checks (S6) |
| open-control-library (137 CDL rules) | Existing open library | Crosswalk and CDL prior art (C9, CDL0) |
| ASHRAE RP-1312, RP-1043 | Paywalled reports; data partly public | Data via LBNL; fault lists only if a public source confirms them |
| Seem control-loop oscillation methods | Patents exist | Use a generic reversal-count method instead |
| Mortar analytics apps | Small, Brick-specific | Crosswalk references |

C7 source review confirms single-zone conditions 2–15 (condition 1 is unused). Draft metadata and hand vectors are distinct from native implementation or family acceptance.
