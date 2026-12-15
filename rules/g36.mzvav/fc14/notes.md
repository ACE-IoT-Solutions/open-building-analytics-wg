# Signed drop across an inactive cooling-coil station pair

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

Canonical FC14 uses the later public Addendum p correction: entering-station mean minus
leaving-station mean >= RSS(enteringAllowance,leavingAllowance) MINUS the nonnegative fan
warming INCLUDED between those stations. States1 and2 are supported. There is no absolute
value and equality is a fault.

## Source edition and fan sign

Public2018 Addendum u prints a PLUS fan term. Public2024 Addendum p physicalPDFpage13,
printed11, visibly strikes that plus and inserts an underlined minus. The current profile
selects that later minus and names the earlier plus as a variant. The sources do not agree
on this sign; no universal edition-independent guideline-compliance claim is made.
The full p bytes freshly match the registered pin; the equation was visually inspected.

The fan parameter is a nonnegative physical warming magnitude. Included0 is an explicit
OBA outside-pair commissioning example, not a universal source geometry/default. The source
publishes nominal physical fan rise1K separately; that does not prove inclusion in an
arbitrary pair. Positive included1 requires a documented fan-between-stations path.
No negative physical fan-rise input, inferred sign, implicit threshold floor or clipping is used.

Exact hand tests select allowances3K/4K, giving RSS5. With included0, a signed drop5 is an
inclusive fault;4.5 is healthy. With qualified included1, canonical threshold is4: drop4 is
an inclusive fault while the older plus formula at the same parameters would require6.
This is an equation/sign counterexample, not a claim of executing the differently configured
OpenFDD variant. With zero allowances and included1, threshold−1 is legitimate: signed−0.5
and equality−1 are faults, while−1.5 is healthy. Never clamp the threshold to zero.

## Qualified reference stations, not exact coil ports

The two local OBA roles denote declared upstream/downstream AIR reference stations for a
target cooling coil and documented thermal path. They do not assert exact S223 coil inlet/
outlet point temperatures. Record actual station locations, intervening components and fan
inclusion. Other thermal effects in the path can complicate component attribution; this
screen does not prove the coil caused the observed change.

The pinned exact `cooling_coil_inlet_air_temperature` and outlet counterpart are qualified
binding witnesses only when actual station/port identity is documented. They are not automatic
aliases. MAT/SAT readings likewise require actual qualified physical station identity; missing
reference columns never trigger a fallback. Pipe entering/leaving tags and water-temperature
Brick classes are not asserted as air-station profiles. All four new reference roles have
honest oba: grounding and null S223/upstream/Brick/Haystack mappings with specific reasons.

An installed target cooling coil and qualified station pair are prerequisites. The public
introductory equipment-selection instruction omits associated tests when a component is
structurally absent. Missing data does not prove absence. MAT/SAT themselves are not required
when the declared references are independently available; no no-MAT blanket omission is added.

## Sensor allowances and original commissioning defaults

Neither public u nor p publishes a universal numeric error for dedicated coil sensors.
They use MAT allowance or dedicated-sensor error for entering evidence, and SAT allowance
or dedicated-sensor error for leaving evidence. MAT3K/SAT1K inheritance is justified only
by actual physical point identity and documented allowance provenance.

This reference-station profile chooses1K per side as explicit OBA commissioning examples,
with defaultSourceoba-original and bounds0..20K. They are not instrument uncertainty claims
or values attributed to ASHRAE. Replace them with documented station allowances. Included
fan0 is also original; nominal physical fan1K remains a separate published fact. All station
windows default300s independently and source persistence is1800s. The no-overrides fixture
is named commissioning-example-defaults because its error/geometry choices are original.

## Independent means and arithmetic availability

Each station has its own past window and current-required evidence. A current null blocks
raw even when a past mean is known; a held hole affects only that station bank. Unequal
windows wait for both actual means. Reference stations are not replaced by current values
or a single shared mean. The changing-station cases are true at300 and healthy at360 with
RSS5: their signed residual decreases6→4.8. The last point has no following duration, so
300..360 still contributes60fault seconds under sampled/held assessment.

Finite opposite-sign±1e308 stations can overflow the literal signed residual. Both overflow
directions are unknown, never infinity faults, healthy coercions or absolute-value shortcuts.
No reassociation or arbitrary input-temperature limit is added. These oracles were authored
before any FC14/FC15 native kernel. A recovery case preserves60s banks through arithmetic
unknown at60, then at90 uses approximately±5e307 means for a finite positive residual1e308.
Assessment recovers before a reset bank could rewarm120. A separate nonzero120s confirmation
case proves an arithmetic-unknown interval clears the streak but not histories/activation.

## Sources and named variants

Primary public Addendum p5.16.14.5/.6a, Table.7 and the FC14 row on physicalPDFpage13/
printed11 establish source inputs, operators, state and averaging/control context. Its full
bytes freshly match registeredSHA4f85b9cf96234af2ddf65ee4c223feec6a19701edcf36b5af94819d7a08189f8.
The earlier u witness is explicitly edition-scoped. Original teaching prose reproduces no
licensed table or clause. No full-guideline or instrument-certification claim is made.

Pinned OpenFDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook, cookbook, registry
and `fc14_chw_coil_dt_inactive.sql` were read independently. Registry FC14 supplies entering/leaving allowances0.638888889K each, fan0.305555556K, cooling inactive ceiling10%, OA minimum5%, heating-on1%, and confirmation600s. NativeSQL uses registry-rendered placeholders and the older PLUS fan form with current exact coil-air port roles; the notebook is symbolic, with no numeric defaults. Cookbook fc14 instead falls back to MIX_TOL0.6388888889 and DELTA_SUPPLY_FAN0.3055555556 when values/aliases are absent, while its EPS_TEMP_PARAM catalog entries default0.638889. Its raw heating-side OR branch explicitly requires fan>0; the corresponding SQL OR branch lacks that local term, although SQL has separate fan/run-proof gates. These artifact-specific controls/defaults are not flattened into one implementation. All retain older PLUS, not the later canonical minus or OBA reference-station roles.
Exact artifact hashes are recorded in the receipt. None supplied expected output. LBNL
MovingAverage/TrueDelay is operator context, not a predicate, uncertainty or placement oracle.

## Shared assessment controls

Fan proof, current validity and complete independent windows precede assessment. Unknown
state remains active but uncovered; known unsupported state excludes its interval from
active assessment. Both preserve banks and clear confirmation. Supported transitions keep
a continuously true streak. Proof false/unknown and oversized gaps reset banks and fan
activation; missing nonsmoothed evidence and arithmetic unknown preserve valid histories.

Only known test start/expiry and mode expiry strictly inside eligible original intervals
create held-input control events. Ordinary confirmation/startup deadlines never invent
samples. Expanded intervals determine duration; series retain original rows. Future mode
claims remain normalized missing through virtual events until a fresh valid original row.
Commissioning overrides mode/persistence only, never current validity, state, proof,
window completeness, startup or the actual source comparison.

## Hand timing and pre-native provenance

The `fault` case isolates persistence with zero windows and a constant true comparison.
Raw is true at0/60/120/180s. Confirmation120 gives false/false/true/true, active/covered180s
and fault60s only from120..180. Final-point truth has no forward duration. No-overrides
source/default or explicitly original commissioning examples are labeled separately.

All78 cases were literal hand-authored inputs, arrays and duration totals before native
FC14 code. All seven kinds, exact boundaries, current/mean distinctions, known/unknown
arithmetic, history retention and control/coverage behavior are covered. No native, AST,
window or timer numerical evaluator generated expectations. Analysis produces typed
presentation only; authored LaTeX matches it exactly. Structural validation, independent
agent review and runtime conformance remain distinct. Carddraft/allnativeabsent awaits
independent review and separate parent authorization; no shared metadata/native files changed.

## Role registry identity and investigation

The20-role proposal adds one exact pinned cooling COMMAND and four honest OBA reference
extensions. Field-readable compaction leaves all original15 parsed role objects EXACTLY
unchanged; original file/object hashes and the proof are recorded separately. Exact4port
roles stay upstream binding witnesses, not registered exact aliases of the new references.

Verify calibration, units, timestamps and actual source/station identity first. Check real
capability and supplied diagnostic state. Document applicable uncertainty and physical fan
inclusion before interpreting a station result. Investigate delivery after input evidence is
sound; this screen alone does not identify a failed component or quantify energy/compliance.

## Sample-by-sample worked vector

This table transcribes the frozen, independently authored `fault` vector; it is not
output generated by an evaluator. The governing arithmetic and timing are derived above.
All source observations and overrides remain downloadable with the vector.

Parameter overrides: `{"confirmationSeconds": 120, "enteringAirError": 3, "enteringAirSmoothingSeconds": 0, "leavingAirError": 4, "leavingAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | cooling_coil_entering_air_temperature_reference=26; cooling_coil_leaving_air_temperature_reference=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | cooling_coil_entering_air_temperature_reference=26; cooling_coil_leaving_air_temperature_reference=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | cooling_coil_entering_air_temperature_reference=26; cooling_coil_leaving_air_temperature_reference=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | cooling_coil_entering_air_temperature_reference=26; cooling_coil_leaving_air_temperature_reference=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
