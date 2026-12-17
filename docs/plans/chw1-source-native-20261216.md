# CHW-1: source-first native batch proposal

Base `45c426fd` in the retained OA checkout. This checkpoint contains source pins,
original draft teaching/card/figure and frozen independent hand expectations only.
It executes neither an upstream renderer/query/pandas rule nor a candidate. No live
card, role vocabulary, schema, capability, registry, kernel or report is changed.

## Selected source and intended scope

Select PostgreSQL CHW-1 from Open-FDD Git
`16b34032255f76fc4ff527c094c1b63f6f7085bd`. Its original SQL is 144 lines and returns
only equipment_id/fault_hours/covered_hours/active_hours/fault_pct. The target is
this exact SQL-primary screen, not an inferred per-row public verdict or full
pandas parity. Preserve the fixed-six source-screening profile, OA profile, other
CHW rules and all other language admissions. Proposed id is `openfdd.chw-1`.

Existing source-intake and eight OA-era Git supplements were checked byte-for-byte
against the exact upstream Git commit (108 members total). The CHW pandas path
also requires quality, run proof, equipment model, binding units/catalog and
pandas-id mapping bodies not present there. Eight additional consulted original
members are pinned under the new packet; original packets remain unchanged.
The initial missing-closure receipt is preserved. A complete executable original
pandas package has not been materialized, and no installed older release is used.

## Source phases that must remain distinct

1. Group missing-resolved-proof check: require_run_proof>=0.5 and no non-NULL
   operating_status gives NULL fault/pct, covered/active0 for that equipment.
2. Per-row physical proof: first non-NULL pump status (>0.05), chiller status
   (>0.05), current (>0.5 A), power (>0.5 kW), flow (>0.0630902 L/s), pump command
   (>0.5), then resolved operating_status (>0.05). Known off blocks later proof.
3. Fixed 900s startup is max(1,ceil900/poll) consecutive physical-on observations,
   current included. Missing-row gaps do not themselves reset startup.
4. Raw condition is lazy CASE: resolved gate, temperature presence, known/on
   physical proof and startup all precede float8 return-minus-supply < min_dt.
5. Positive forward microsecond intervals≤3600s count whole; longer gaps hold0
   and break the following confirmation streak. Last hold0. Current interval is
   included before comparing streak>=confirmation. Never split/backfill it.
6. Resolved proof supplies active denominator independently of physical startup;
   gate off makes all eligible holds active but does not disable physical proof.
7. Retain original NUMERIC operation/order/scale for five aggregate fields. Exact
   PG decimal text remains pending an independently authorized original probe.

The tuner adapter must preserve original defaults/ranges/order: min_dt 2.222222 K
[0.555556,6.666667], confirm_min 15 [0,60], require_run_proof 1 [0,1]. Poll is finite
and>=1 for the original renderer. Legacy require_operational_gate is removed in
favor of new require_run_proof; explicit new value wins even if discarded old
value is invalid. Retired startup_delay_min/minimum_active_coverage_pct refuse.
Canonical numeric-kind rules may deliberately narrow original API bool-poll
acceptance, but must document that difference. No startup/gap user tuner is added.

## Independent packet and source-domain limits

`docs/evidence/chw1-source-hand-authority-20261216/_generated/hand.json` freezes 35
hand cases, all seven minimum kinds. Every complete expected source aggregate is
encoded as reduced rational hour/percent values, or NULL/no result. Raw/startup/
proof/confirmation bits are internal hand witnesses, not a promised public row
contract. The materializer performs only arithmetic on declared literal totals;
it imports no candidate/upstream function and derives no predicate from inputs.
Original 35 file pins remain fixed; seven distinct source controls are separately
frozen (group split, source sorting, ambiguity exclusion, missing-column refusal,
two arithmetic-laziness/overflow cases and a minimum-subnormal subtraction).
Eight additional exact status/gate threshold cases are frozen separately; the
original 35 base case bytes remain unchanged.

The default fault calculation is 300/1500s=20%; a strict min_dt equality is false.
Irregular cadence yields 1200/1620s=2000/27%, illustrating row startup and whole
confirmation-crossing hold. Gap-boundary controls distinguish 3600 from 3601s.
Poll 600/poll 900 and confirmation 0/60min controls expose rounding/timing shortcuts.
Proof controls cover priority/off/NULL and every current/power/flow/command edge.

Proposed canonical source domain: one explicitly qualified equipment/site/loop;
finite binary64 numeric cells or NULL (no bool/object coercion); explicit source
units; required temperature columns present (possibly NULL); optional columns
explicitly supplied or declared unbound and filled NULL by a named adapter; unique
strictly increasing UTC microsecond clocks, bounded resource policy. SQL sorts
unique clocks and partitions equipment; source-only grouping/sorting controls do
not imply public multi-equipment or silent sorting. Duplicate-clock ordering has
no deterministic golden and is explicitly excluded. Empty input is no group,
distinct from a singleton all-zero aggregate. No missing-column/NULL conflation.

The SQL case lacking a physical proof still has meaningful resolved-proof and
coverage semantics. Neither 0 fault hours nor positive active hours establish
physical health. Quality filtering, model proof inference and pandas assessment
statuses are not silently imported into this SQL screen.

## Physical role and presentation boundary

The paired measurements are chilled-water supply leaving and return entering an
explicitly qualified loop/plant analysis boundary. Equipment kinds are the source
registry's chiller/chwPlant, not evidence of a specific chiller topology. No
condenser circuit, pump location, equipment port order, feeder or served load is
inferred. Optional proof signals may be shown as logical proof evidence beside a
schematic, not invented thermodynamic ports.

Required source roles: supply_chilled_water_temperature and
return_chilled_water_temperature. Optional: pump_operating_status,
chiller_operating_status, chiller_electric_current, chiller_electric_power,
chilled_water_volume_flow_rate, chilled_water_pump_command, operating_status.
Most plain water-role names are not yet registered in the OBA vocabulary; do not
borrow schedule_runtime-prefixed roles as equivalent water measurement bindings.
Propose explicit canonical SI role additions with original rationale and qualified
source bindings. Source temperatures °C, flow L/s and power kW remain explicit in
the raw profile; any SI adapter needs independently declared conversion controls.
Mathematical difference equivalence is not automatic binary64 offset equivalence.

Draft pipeline key `chilledWaterLowDelta` selects separate proposed profile
`openfdd-chw-low-dt-postgres-16b34032-v1`, aggregate contract
`oba-openfdd-chw-low-dt-aggregate-v1`. Planned outer shape is profileId/equipmentId/
aggregate (null or five exact source fields), Level 1 only. Draft card/notes/figure
are unregistered under `card-draft/`, all six capabilities NIM. The current schema
does not yet accept this draft; do not pass it off as validated production data.
Root's diagram can anchor exact required/optional measurement names without
normalizing unrelated operands or evaluating faults on the main thread.

## Native implementation and acceptance sequence after review

First Root reviews hand arithmetic, source/physical domain and pandas difference
ledger. Only then execute the original renderer API and original PostgreSQL 17.12
SELECT in an owned TEMP/rollback probe, preserving every decimal/error/SQLSTATE and
first disagreement. Keep render refusals distinct from CLI wrapper exit statuses.
Any original pandas probe is a separate, explicitly scoped full-ABI exercise with
original catalog, equipment kind, attrs/quality policy and complete source closure.
No source or hand expected is edited to fit a candidate.

Then hand-write private idiomatic Python/Rust modules. Existing Source primitives
may be reused for exact clocks, float8 arithmetic, held time, confirmation and
NUMERIC operations only after reviewing identical semantics. Fixed-six predicate,
proof, no-proof and summary policy cannot be reused wholesale: CHW proof ordering,
startup, active denominator and nullable group override differ. Never widen its
selector/gates or derive a kernel from the draft logic graph. Keep modules <500
lines and run pinned Rust 1.85/Python 3.13 quality.

Public integration needs a reviewed additive schema migration: preserve v1 and OA
branches, add a closed CHW aggregate branch plus bidirectional card-id/pipeline/
output/schema references, typed declarations, roles, source/diagnostic contracts,
exact closed membership and a dedicated unavailable registry/gate. No actual
capability becomes available until independent original-source comparison,
full seven-kind native conformance and real physical installed/extracted package
gates pass. Full error priority/overflow/decimal wire must be frozen before public
API admission. Matrix/portal output must stay separate Level 1; exclude the new
pipeline from CanonicalRule and never infer raw/confirmed state from aggregates.
No DuckDB/R/native-other-CHW/WASM/timing or global report refresh is included.
