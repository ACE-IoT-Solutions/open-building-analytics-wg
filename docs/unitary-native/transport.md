# FCU native JSON admission v1

Transport `oba-unitary-fcu-json-v1` binds existing science policy
`oba-g36-fcu-sz-60s-v1`. These are educational reference screens, not commissioned
controls. The first native transport supports derived FCU states only and canonical
IDs `g36.fcu.fc01` through `g36.fcu.fc05`; no SZ identity or supplied-state override.

## Public boundary and exact request

The selected canonical ID is an external API argument. Preflight resolves unknown
ID, then unavailable selected capability, then inconsistent card ID/family/fixed
pipeline policy/classifier/native path. This completes before string conversion,
JSON parsing, file opening, iteration, properties or any other caller payload access.
Future public paths are `packages/python/src/open_building_analytics/unitary/public.py`
and `packages/rust/crates/oba-rules/src/unitary/mod.rs`. This freeze changes no card.

Only raw JSON text crosses the evaluator ABI. Exact root keys are `transportId`,
`policyId`, `equipmentId`, `unitaryBinding`, `timestampsUtc`, `columns`, `parameters`,
`measurementWindowsSeconds`, all required. Empty parameter/window objects select
independent documented defaults. Equipment ID and binding.hardwareId are equal,
nonempty exact strings. No stripping, numeric conversion, case folding or aliasing.
If an equipment_id column is present, every cell must be that same string.

The binding conforms to existing `spec/unitary-binding.schema.json`, family=fcu.
No supplied-state field exists. Heating/cooling presence agrees with each tagged
coil declaration; installed coils require their own command columns, absent coils
forbid command binding. Proof, suppression and latest served-group mode columns
are explicit, different channels. Their scopes and all served-group history remain
caller-qualified, never inferred. Condition FC4/5 additionally require an explicit
returnSensorInstalled Boolean; a true structural prerequisite requires the qualified
own-FCU temperatureGeometry. Outside-pair included fan rise is zero. An effective
includedFanRise parameter must equal temperatureGeometry.includedFanRiseK when that
geometry is supplied; this cross-check follows typed parameter validation and uses
the parameters error at /parameters/includedFanRise. No contradictory pair is admitted.

Registry current/mean operand columnSymbols S/R/SP retain their names. Installed
coil H/C operands resolve through their explicit commandColumn bindings, not through
an alias or feedback fallback. Distinct required role channels cannot bind one column;
only a registry-declared repeated use of the same physical role may share it.
Unknown scalar columns remain inert sentinels; do not discover additional evidence.

## Strict lexical and numerical ingress

Accept only RFC8259 JSON text with an object root. Reject duplicate decoded keys at
any depth, trailing tokens, bare NaN/Infinity, malformed Unicode and unpaired UTF16
surrogates. Treat private serializer marker names as ordinary literal object keys;
never collapse an object to a scalar number. Preserve each numeric token/kind until
its context is known. Scientific notation is ordinary JSON number syntax.

Static binding and parameters must project to finite IEEE754 binary64 and obey
selected-rule bounds. Boolean/string/null are not numbers. Column cells may be only
number/string/Boolean/null; preserve their kinds. Numeric overflow in a history
cell becomes invalid/nonfinite evidence, not infinity JSON and not a transport
refusal. Boolean/text/null and out-of-domain finite values remain row-unknown under
the applicable role contract; never parse text as a measurement. Finite projection
uses nearest binary64, ties to even; underflow may produce signed zero, whose sign
is retained. Nonfinite arithmetic results are represented as null plus a reason.

Parameters are only the selected registry record's names except vector-only
allMeasurementWindowSeconds, which is always refused here. Missing parameters use
that record's declared defaults. Measurement windows are separate S/R symbol keys,
only for actual temperature banks of the selected condition, independently finite
nonnegative seconds; each omitted bank defaults to300s. FC1 has no temperature bank
and therefore accepts only an empty map. An external conformance adapter may expand
old hand-vector shorthand into this map, leaving every source byte unchanged.

## Clock, structure and refusal precedence

Array lengths equal timestampsUtc length, including optional sentinel columns. An
empty batch is valid. Clock strings are Gregorian year0001..9999, exact
YYYY-MM-DDTHH:MM:SS with optional1..6 fractional digits and suffix Z. Leap seconds,
other offsets, invalid calendar dates and null clocks refuse. Parse integer
microseconds: timestamps strictly increase; each positive step is a multiple of
60,000,000us. Missing integral grid steps are excluded gaps, not interpolations.
The first timestamp anchors the grid; it need not fall on an absolute minute.

Use ordered errors in `spec/unitary-native/fcu-v1/error-policy.json`: preflight;
complete strict JSON; literal object root; required then unknown root fields;
transport/policy; equipment; binding; parameters; windows; array/scalar shapes and
lengths; original clock; then structural availability and bound-column presence.
Do not let structural omission conceal malformed payload/calendar. When a selected
condition is structurally unavailable, its predicate columns are not required.

Within binding checks: existing schema property declaration order, then installed
consistency, family, identity, condition prerequisites/geometry, channel collisions.
Within parameters/windows and column maps use Unicode code-point key order; within
arrays ascending row. Missing required columns use sorted column names. Shape
failure suffix is empty for a nonarray or wrong length, otherwise /row for a
container cell. Nonarray timestampsUtc uses request_shape at /timestampsUtc;
invalid individual clock uses invalid_timestamp at /timestampsUtc/row. Nonobject
parameters/windows/columns/binding uses its group's code at the group path.

Error envelopes have exactly transportId, policyId, ruleId, error:{code,path,message}.
ruleId is selected canonical ID, or null for unknown ID. Never echo caller payload,
private parser text or evidence paths. JSON Pointer components escape ~ and /.
Legacy controls project invalid_configuration/invalid_timestamp and row as needed;
their original files and schema remain unchanged. A failure has no success result.
