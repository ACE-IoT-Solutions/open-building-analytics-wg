# Zone humidity band

Unpublished original teaching draft • CC BY4.0 • canonical profile `oba-zone-comfort-si-pandas-v1` • all implementations NIM. Educational reference screening logic, not commissioned controls.

## 1. Plain description

Screens occupied observations for relative humidity outside a selected band. A zone sensor supplies the first choice; return-air humidity is used only under the declared fan eligibility rule.

## 2. Why it matters

Repeated out-of-band observations help organize a comfort, moisture or sensor investigation. The chosen educational band is not a universal acceptance criterion for every occupancy or specialist space. The thresholds below are implementation choices supported by [Pinned OpenFDD predicates](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/open_fdd/rules/cookbook_catalog.py#L1500-L1511) and [catalog definition](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/open_fdd/rules/cookbook_catalog.py#L2721-L2731), not copied standard requirements.

## 3. Applicability

The proposed catalog includes VAV, other zone, heat-pump and baseboard contexts; RH additionally includes air handlers. Equipment applicability is explicit and does not infer type from an identifier. These three rules are exempt from a separate equipment run-proof gate; modeled occupancy still controls default assessment. If occupancy is unavailable and require_occupied is true, the result is not assessed. Available unoccupied context suppresses raw faults; disabling the outer operational gate does not silently disable the kernel's require_occupied policy.

## 4. Inputs

| Logical binding | Unit/carrier | Missing behavior |
|---|---|---|
| zone_air_relative_humidity | RH ratio, unit1 | Preferred per-cell observation; optional. |
| return_air_relative_humidity | RH ratio, unit1 | Fallback only where zone RH is missing and fan eligibility is true. |
| supply_fan_operating_status / supply_fan_command | dimensionless signal, unit1 | Status first; command is consulted only where status is missing. |
| occupancy_status / commissioned calendar | opaque context, unit1 | Default occupied assessment context. |

These are internal logical names; proposed dedicated global role bindings remain unapplied. Explicit sourceUnit conversion precedes evaluation and records original/effective carriers. Numeric-looking strings are not canonical numeric observations. Actual finite numbers and Booleans are distinct; Boolean-containing signal channels preserve object identity while homogeneous numeric channels remain float64. On RH fallback, status0.0/False blocks command fallback; only missing status permits command. Fractional signal0.5 exceeds0.05; no0/1 cap or magnitude-based percent guess is made.

## 5. Math

$$
h_i=\begin{cases}z_i&\operatorname{present}(z_i)\\r_i&\text{otherwise}\end{cases},\quad F_i=(s_i>0.05)\text{, else }(u_i>0.05)\text{ only if }s_i\text{ missing},\quad R_i=\operatorname{present}(h_i)\land(\operatorname{present}(z_i)\lor F_i)\land(h_i<a\lor h_i>b)\land O_i
$$

| Symbol | Meaning |
|---|---|
| z,r,h | zone, return and selected RH ratios |
| s,u,F | status, command and fan eligibility |
| a,b | rh_low_ratio0.3, rh_high_ratio0.6 |
| O | occupied mask |

Only direct admitted SI values enter these predicates. Strict equality is not an exceedance. Mask truth is later combined with gate and confirmation owners; it is not already fault duration.

## 6. Diagrams

![Equipment and logical observations](figures/equipment.svg)

![Ordered screening logic](figures/logic.svg)

![Retrospective forward holds and confirmation](figures/timing.svg)

The drawings are original explanatory schematics, not commissioned wiring or a live trend. For a datetime row i, use its forward interval to the next row. A positive interval at most3600s contributes its duration; a negative, duplicate or over3600s interval contributes zero. The terminal row contributes zero duration. Confirmation default300s accumulates eligible held time in the active raw streak; the current row includes its own forward hold. This retrospective accounting is not an online300s waiting promise. A preceding gap greater than3600s resets the next streak. An irregular grid is not replaced by a nominal sample count. Startup is a separate row-based occupancy gate using ceil(startup_seconds/max(poll_seconds,1)); its default0 adds no holdoff.

## 7. Parameters

| Parameter | Unit | Default | Declared domain / basis |
|---|---|---|---|
| rh_low_ratio | RH ratio, unit1 | 0.3 | Finite binary64 configuration. |
| rh_high_ratio | RH ratio, unit1 | 0.6 | Finite binary64 configuration; no invented0..1 observation clamp. |
| confirm_seconds | s | 300 | Finite binary64 canonical configuration; original Source default is separately recorded. |
| startup_seconds | s | 0 | Finite binary64; no-delay branch at≤0. |
| minimum_active_coverage_pct | % | 5 | Finite binary64; compares occupancy-gate coverage. |
| min_valid_coverage | ratio | 0.5 | Finite binary64; quality metric threshold. |
| require_occupied | Boolean | true | Exact Boolean configuration. |
| require_operational_gates | Boolean | true | Exact Boolean configuration. |

These are draft API domains, not recommended commissioned tuning ranges. No extra min/max cap is proposed here. The maximum eligible hold3600s is a fixed timing policy, not a new adjustable parameter. apply_quality defaults true; skip_weather_merge defaults false. Do not confuse a false configuration flag with an opaque observed occupancy value.

## 8. Worked example

The frozen fault hand has zone RH0.25 at every row, occupied context and no fan dependency because zone RH is present. Since0.25<0.3, all raw flags are true. At exactly0.3 or0.6 both strict out-of-band comparisons are false. A0.5 signal is retained as0.5; it is not guessed to mean50% or coerced to a Boolean at ingress.

| Row time,s | Raw | Forward hold,s | Confirmed | Counted fault hold,s |
|---|---|---|---|---|
| 0 | true | 300 | true | 300 |
| 300 | true | 300 | true | 300 |
| 600 | true | 300 | true | 300 |
| 900 | true | 0 | true | 0 |

This is the independently frozen `openfdd.zone-rh--fault` hand, not a candidate run. Total fault time900/3600=0.25h; four confirmed samples do not mean four300s holds. Active time is also0.25h, so this hand's percentage is100%. The frozen notes string rounds the displayed hours; the typed0.25h value remains authoritative. Full raw/confirmed indices, quality, counts and all19 logical fields remain separate expected evidence.

## 9. False positives and limits

No role is universally required because zone and return paths are alternatives. Missing RH can produce rawfalse and even PASS in an assessed branch: that is not proof of acceptable comfort. Return RH without either usable fan point has a separate missing-fan skip; an existing all-off fan can instead suppress judgment. Missing-data outcomes must be read with quality and gate evidence. Canonical wrong-kind/nonfinite numeric observations are semantic unknowns even when apply_quality is false. With cleanup disabled, finite physical-invalid values may reach the predicate while quality reasons remain visible. Commissioned legacy quantity/bound ownership is still under review; the negative-value/no-bound source finding is not resolved by this page. Weather enrichment adds context and derived plots/metrics; it does not establish provider equivalence or full calendar/clock-domain qualification.

## 10. Likely causes and next checks

Check RH calibration, location and wetting; compare zone and return trends; inspect fan status/command quality, outdoor moisture, humidification/dehumidification and relevant schedules. Review raw carriers, effective units, occupancy, gaps, quality reasons and target provenance before treating a flag as a physical fault. No automatic control action is prescribed.

## 11. Variants

The Source profile uses percent RH and its own command-normalization behavior. The canonical profile uses explicit ratio and numeric/Boolean signal bindings; percent conversion, if commissioned, occurs once at the boundary with a witness. No generic numeric replacement of the Boolean ontology roles is implied. Source compatibility's43 files, the separately observed40 weather controls, and27 canonical hand records retain their exact prior identities. No source or field assessment is newly verified by this teaching draft.

## 12. Provenance

Basis: open-source-code for the pinned OpenFDD16b34032 predicate/catalog and original runner/calendar structure; oba-original for direct-SI binding, seconds, fingerprint contract, hand derivations and these words/figures. [Pinned OpenFDD predicates](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/open_fdd/rules/cookbook_catalog.py#L1500-L1511) and [catalog definition](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/open_fdd/rules/cookbook_catalog.py#L2721-L2731). Exact local witnesses and hashes are in `../AUTHOR-BASIS.json`; canonical contract freeze3 and source-successor3 are named separately. OpenFDD code is MIT; no code or standard clause/table is reproduced here. Original prose and all three figures: ©2026 Open Building Analytics contributors, licensed CC BY4.0. See [licence terms](https://creativecommons.org/licenses/by/4.0/). Attribution should retain title, author, licence and changes.

## 13. Implementations

| Language | Current canonical status |
|---|---|
| Python | NIM; handwritten source pending private whole qualification and installed admission. |
| Rust / SQL / R / Axon / CDL | NIM for this canonical profile. |

Nothing on this page promotes a card, grants a conformance level, registers a vector, claims whole-rule verification or changes current reports. Named Source-profile qualifications have their own dated scope. Proposed schema, roles, publication and physical artifact gates remain Root-owned prerequisites.

## 14. Vectors

The frozen21 minimum hands cover healthy, fault, boundary, missing, gap, gate_off and irregular for each rule; six additional whole-result weather/quality hands make27. All are unexecuted canonical hand expectations at this source epoch. The39 successor3 supplements address carrier/binding/configuration/plot/quantity details; they are not replacement seven-kind vectors. Downloadable publication/registry wiring is pending; no fabricated CSV or transformed expected values are supplied here. Exact case IDs and original pins are linked in `../AUTHOR-BASIS.json`; no expected bytes are edited by this draft.
