# Proposed canonical SI to pinned source-wire adapter v1

Canonical OBA roles and controls retain the project's SI contract. New aggregate terminal-unit flow is a distinct aggregate role in m³/s, not an alias of AHU actual supply flow. Delays are seconds. Original Open-FDD tuner keys, units, defaults, bounds and alias behavior remain unchanged source-wire metadata in controls.json. This file proposes the explicit one-way adapter used identically for native evaluation and the upstream differential target; it is not implementation code or a numerical oracle.

## Exact operation order

1. Parse canonical finite inputs and explicit overrides as IEEE754 binary64. Retain the actual explicit canonical override key set; resolved defaults are not explicit overrides.
2. Map canonical role/control names to pinned wire names. Temperatures°C, pressurePa, percentages and dimensionless statuses retain their numerical binary64 values.
3. For each aggregate flow input and design-flow control, wire L/s = binary64(canonical m³/s *1000.0), exactly one multiplication. Do not divide source values back to canonical and feed that different value to the oracle.
4. For confirmation, wire confirm_min = binary64(canonical confirmationSeconds /60.0), exactly one division. The source renderer subsequently computes CONFIRM_SECONDS = binary64(confirm_min*60.0); the renderer preserves its exact formatted literal TEXT and PostgreSQL type route; native source-profile logic uses that admitted decimal literal, not an algebraically simplified original canonical value.
5. Apply the pinned wire tuner's finite/bounds validation. Any unrepresentable conversion fails closed; no clipping, silent saturation or fabricated source result. Canonical card bounds are converted from the source limits and must admit only values whose converted wire values pass the original limits; freeze endpoint rounding when authoring cards.
6. Apply legacy master precedence using only explicitly supplied wire keys, as render_rule.py does. Explicit mix_tol sets unsupplied eps children, and explicit supply_tol sets eps_sat unless eps_sat was supplied. Native and oracle get the same admitted wire inputs, effective wire parameters and explicit override set.

All source internal constants remain pinned; they are not new user tuners. pollSeconds is an execution-cadence control in seconds, default 300, minimum 1 and documented OBA API maximum 86400. The source renderer has no corresponding finite upper cap; this OBA limit is disclosed. No implicit median cadence or resampling occurs.

## Canonical control names

| Canonical control | Pinned source key | Canonical unit → source unit |
|---|---|---|
| confirmationSeconds | confirm_min | s → min, divide60 |
| pressureError | eps_dsp | Pa identity |
| fanSpeedError | eps_vfd_spd | % identity |
| mixedAirError / returnAirError / outdoorAirError / supplyAirError | eps_mat / eps_rat / eps_oat / eps_sat | K identity |
| mixTolerance / supplyTolerance | mix_tol / supply_tol | K identity; legacy master semantics retained |
| supplyFanTemperatureRise | delta_supply_fan | K identity |
| minimumTemperatureSeparation | oat_rat_delta_min | K identity |
| outdoorAirFractionError | eps_airflow | percentage points identity; never divide this key by100 |
| designMinimumOutdoorAirFlow | min_flow_design | m³/s → L/s, multiply1000 |
| economizerMinimumPosition / economizerFullOpen | econ_min_pos / econ_full_open | % identity |
| coolingOnMinimum / coolingInactiveMaximum / heatingOnMinimum | clg_on_min / clg_inactive_max / htg_on_min | % identity |
| fullHeatingCommand / fullCoolingCommand | htg_full_min / clg_full_min | % identity |
| maxEntriesPerState | delta_os_max | 1 identity; source permits finite fractional tuner values in its bounds |
| requireRunProof | require_run_proof | 1 identity; gate is enabled when value>=0.5 |
| pollSeconds | poll_seconds argument | s identity; execution binding, not an upstream registry tuner |

The four dedicated coil sensor allowances can use canonical enteringAirError/leavingAirError with exact per-rule eps_ccet/eps_cclt or eps_hcet/eps_hclt mappings. Do not mix cooling and heating source keys.

For example, the source default design 2359.735L/s has canonical nominal2.359735m³/s; its actual admitted wire value is the binary64 result of2.359735*1000. A source confirmation 10min has canonical default 600s; its admitted wire control is 600/60=10 and effective source threshold 10*60=600s. Preserve both source defaults and actual effective wire values; do not claim decimal identities prove all f64 round trips are exact.

## Diagnostics and independent arithmetic

Expose versioned execution diagnostics containing adapter/profile IDs, effective wire input operands and parameters, explicit canonical/wire override key sets, source fixed constants and source suppression flags. String key sets belong in a typed execution-diagnostics block rather than pretending they are Float64 series. Numerical wire operands used in the expression may also appear as ordinary diagnostic series for the scrubber. Return actual admitted values; TypeScript must not reconstruct rule arithmetic.

New hand vectors start with canonical SI inputs. Their basis independently derives admitted wire operands and then applies the source predicate/timer; it never starts from a desired wire result and silently round-trips it. Prefer binary-exact canonical values for exact strict-boundary witnesses, and include explicit nonexact conversion witnesses. The upstream differential target receives the same adapted wire values, not the original external sample's superficially similar decimal values.

An optional typed sourceEvidence record may retain original external source-wire values for provenance, but is separate from canonical inputs and never overrides them silently. No sourceEvidence input is needed for the default v1 pipeline.

## Timestamp wire precision

PostgreSQL timestamptz and interval resolution is one microsecond; SQL timestamp precision is limited to six fractional digits. See [PostgreSQL17 datetime types](https://www.postgresql.org/docs/17/datatype-datetime.html), independently read2026-12-14. UTC session binding remains mandatory for clock-hour grouping.

Before fractional-time vectors are frozen, define the adapter's admitted UTC microsecond ticks and fail closed for finer/non-roundtrippable evidence rather than silently truncating. Native source-profile holds must derive from the same wire tick differences as PostgreSQL, rather than subtracting large binary64 Unix coordinates and assuming they equal timestamp subtraction. Source held totals are retained before the hours conversion. This is a codec/profile boundary, not permission to infer a timezone or add synthetic rows. Whole-second hand examples above require no timestamp rounding.

The binary64 adapter is not the whole SQL arithmetic contract. Parameter literal TEXT, typed NUMERIC/float8 operation routes, exact microsecond differences, decimal rounding and exact-string sourceSummary are specified in pg17-numeric-codec.md. The proposal remains held for peer review of that codec before any rule vectors or native implementation.
