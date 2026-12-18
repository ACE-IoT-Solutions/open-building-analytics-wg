# Primary CW3 concrete public contract checkpoint

Source proposal, before registration or exported evaluator. Implements the approved
boundary amendment, not the superseded SQL-only identity proposal. Actual card,
profile and all six global capabilities remain unavailable. The source-primary
identities preserve CW-APR-1, CW-FAN-1 and CW-OPT-1 as
`openfdd.cw-apr-1`, `openfdd.cw-fan-1`, `openfdd.cw-opt-1`.
Their selected profile is `openfdd-condenser-water-pandas-16b34032-v1`.
Three separate `-postgres-aggregate` cards may later preserve SQL semantics;
these do not earn another three unique-source breadth credits.

## Meaning and interfaces

Python proposed dedicated `condenser_water.evaluate_exact(rule_id, raw_json)` and
Rust `condenser_water::evaluate_raw(rule_id, raw_json)` select this fixed primary
profile. A separate aggregate-variant API must not overload a semantics mode here.
Production gate validates fixed physical cards, profile, membership and authority
before selector, before payload. There is no caller root, descriptor or precomputed
state. Default unavailable artifacts refuse even a poisoned payload/bad selector.
Qualification must use installed/extracted physical artifacts, not private readers.

One commissioned analysis boundary per request: identity, exact UTC clocks,
named measurement columns, physical binding ledger, optional weather sidecar and
typed configuration. No inferred equipment association or supplied ON/fault mask.
The source adapter's equipment-class policy is explicitly CHILLER→CHW_PLANT;
this is an analysis context, not a claim that all measurements belong to one chiller.
External hardware identity stays nonblank and separate from source labels.

Use the existing qualified exact UTC owner and microsecond domain, strictly
increasing unique clocks, including empty histories, modern1us and full supported
bounds. Never subtract epoch doubles. Weather uses its own ordered unique UTC
clock, latest nonmissing evidence per variable, age<=1500s, no future backfill;
own valid weather values take precedence. Source-derived dew point/wet bulb use
DB/RH, not an invented DB+dew-point wet-bulb equation.

## Input and unit boundary

All measurement cells are finite IEEE binary64 numbers or explicit NULL. Reject
Boolean/text/objects/number-marker objects; never coerce them to evidence. Preserve
negative zero and original numeric tokens through strict JSON transport. Apply
existing strict JSON depth/Unicode/duplicate policy explicitly in the selected
transport; do not reuse the permissive laboratory capture DTO as public ingress.
Nonfinite input treatment is a declared transport difference from pandas carriers;
computed IEEE overflow is retained in ordered detector comparisons, not silently
converted to missing. Parameters are finite typed values with declared bounds.

Canonical SI adapter: absolute temperatures K, differences K, flow m3/s, power W,
current A, RH fraction1, and dimensionless numeric status evidence1. Convert K to
source °C by subtraction273.15, flow to L/s by multiplication1000, power to kW by
division1000, RH fraction to source percent by multiplication100. Temperature
*differences* are not offset. These operations may round; no universal SI/source
round-trip or all-threshold bit equivalence is promised. Freeze independent
conversion controls before executing that facade.

A separately labelled source-unit adapter retains original °C/L/s/kW/% numbers,
original source keys and ordered equations for exact original-oracle comparison.
It is source-profile input, not a claim of global canonical SI availability.
Both adapters must preserve all supported physical evidence priorities. Input
columns do not silently change units based on magnitude or a familiar point name.

Required source role bindings are supply_condenser_water_temperature and
weather_service_air_wet_bulb_temperature, plus cooling_tower_fan_command or its
whole-column supply_fan_command fallback for APR/FAN. Wet bulb may instead be
obtained through the explicitly bound weather derivation path; absent/NULL evidence
retains the original skipped status, not a fabricated healthy result.

The full physical proof priority is preserved in native code: pump status,
chilled-water pump status, hw-pump-status, chiller status, compressor status,
pump-speed-feedback, pump-current, chiller_electric_current, pump-power,
chiller_electric_power, chilled_water_volume_flow_rate, water-flow; then pump-cmd,
chilled_water_pump_command, hw-pump-cmd. The repeated original current entry has
no changed behavior. Known off blocks lower priorities; whole-column missing
permits fallback. Resolved operating_status and its own/feeding-equipment
binding provenance are distinct from that physical gate, never caller-supplied ON.

Some legacy source aliases do not have a pinned authoritative physical unit in
the unified vocabulary. Do not assign a canonical numeric ontology/unit by spelling.
The source-unit adapter can retain their explicitly identified observed channel
and source-value unit; canonical SI conversion needs a reviewed quantity/unit
ledger. This is a narrow metadata decision still open, not a reason to omit their
scientific source branch or emulate arbitrary pandas objects. In particular numeric
fan command>0.5 is not95% full speed or an assertion of s223BinaryOnOff.

## Fixed scientific policy and parameters

Choose official parity quality normalizationOFF, assessmentON, gatesON. The
quality assessment still computes its original source reasons/confidence; it does
not delete observations. Source quality's underscore/hyphen behavior is preserved.
Expose exact rule parameter defaults: APR approach_max4.444444K; FAN cw_approach
3.888889K and excess_beyond_approach2.777778K; OPT cw_approach3.888889K and
cw_slack1.111111K. Confirmation900s, startup600s as source row count from explicit
poll cadence, minimum active coverage5%, minimum valid coverage0.5. Retired
source tower_fan_hi0.95 is documented unused, not presented as an operative control.

If legacy numeric gate flags are exposed, preserve physical int-truncation versus
resolved>=0.5 distinction and old/new alias precedence; otherwise expose typed
fixed policy rather than silently translating0.9 to a different source decision.
Confirmation/gap rules retain source held-time behavior, current held interval,
last hold0 and gaps>3600s. Clock ownership and empty/irregular inputs remain exact.

APR: (water−WB)>approach_max after strict fan>0.5. FAN: (water−WB)>
(cw_approach+excess), distinct from SQL's addition order. OPT: water<
((WB+cw_approach)−slack). Preserve expression order, finite overflow and equality.
No extra source hardware startup/gate/equation is borrowed from SQL variants.

## Complete result and acceptance

Response includes fixed profile/rule/boundary identity; eligibility/status/missing
roles; exact timestamps; full raw/confirmed arrays; physical active and resolved
proof evidence as separately labelled computed arrays; held seconds; native source
summary, counts and tuple fault hours; rounded official parity display hours and
percent; source summary notes; and all promised quality/gate metadata. Keep
computed evidence distinct from measured channels. No three-state canonical claim
is inferred from source false-on-missing behavior. Retain all observations in the
owner; bounded200-row UI views and exact full exports can follow qualification.
Do not promise unimplemented generic legacy plots, OAT display diagnostics,
repr-based parameter fingerprints or dataframe dtype/name wrappers.

Independent ordinary acceptance: seven minimum kinds per primary card plus clock,
proof, threshold, missing/weather and finite-overflow controls, expected from the
pinned source or hand arithmetic. Existing Python110 full laboratory matches,
Rust raw74, typed physical73 and composed scientific36 are reusable evidence with
their exact scopes, not public API/package or full native83 conformance. All83
original twins still need native match-or-explained accounting; unsupported carrier
choices are explicit differences, not unexplained scientific mismatches.

Next after review: close the legacy-role unit ledger; freeze literal public
transport vectors/projection from original bodies; implement thin P/R public
facades and sample owner; register three unavailable cards/schemas/roles and
closed authority with exact reversible shared metadata projections; run ordinary
quality and normal profile conformance, then actual positive/unavailable/bad
physical artifact gates before capability changes. No new oracle replay is needed
for already frozen source observations. Educational reference screening only,
not commissioned controls or live actuation.
