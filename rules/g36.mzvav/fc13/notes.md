# Supply air too warm at full cooling command

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

FC13 requires an independent SAT mean strictly above the current own-AHU supply setpoint
plus its allowance, together with an inclusive current full-cooling command condition.
Defaults are SAT300s, allowance1K, current cooling-valve command>=99% and persistence1800s.
Supported diagnostic states are3 and4. No fan term, VFD allowance or valve-error subtraction
belongs in this equation.

## Current controller signals, processed SAT

SAT alone has a window. Setpoint and commanded cooling-valve opening are current, never
averaged. A valid command below99% makes this fault predicate healthy false and covered;
a nonfinite or out-of-range command makes eligibility false/unknown and assessment unknown.
The separate eligibility graph requires canonical current percent0..100. It clears confirmation
without restarting fan activation or clearing valid SAT history. Commissioning cannot bypass it.

Use exact pinned `cooling_valve_position_command`, not measured feedback, terminal cooling,
a generic cooling enable or an inferred fractional signal. The pinned role lists a possible
feedback fallback; this profile explicitly does not enable it. Canonical0.99 is0.99%, not99%.
A fractional controller source needs explicit boundary conversion, never magnitude inference.
The own-AHU measured SAT and effective supply setpoint must not be replaced by propagated
terminal/zone signals. The SAT setpoint is current even during a reset transient.

Synthetic API-boundary cases exercise valid command0 and a configured full threshold0
while consuming an explicitly supplied state. They do not reclassify that state internally
or license an inconsistent production classifier binding. Real capability/topology/state
must be established separately. No MAT is required; structural absence of cooling capability
means omit its associated test under the public general equipment-selection instruction.
Missing current evidence does not establish structural absence.

## Strict and inclusive hand boundaries

With SP20 and allowance1, SAT21 is healthy equality;21.5 is a fault at a full command.
Current99 exactly meets the full threshold;98.5 is healthy below it. Both temperature and
command conditions must hold. Healthy equality or valid-low command breaks a true streak
but remains covered; invalid command breaks it as unknown and reduces coverage.

The SAT30→20 example at300s retains past mean30, then28 at360; both exceed21 despite
healthy current-SAT substitution. A current setpoint20→40 reset instead raises its threshold41
immediately, making meanSAT30 healthy. Current command100→98 likewise makes the result
healthy immediately, without an invented command mean. Invalid command at300 preserves
complete SAT history, so valid recovery360 assesses without another300s warmup.

The `fault` case isolates timing with zero windows: SAT30>20+1 and current100>=99. Raw is
true at0/60/120/180s; confirmation120 gives false/false/true/true. Active/covered180s and
fault60s come only from120..180; final-point truth has no forward duration. The no-overrides
case separately exercises the published300s/1800s defaults. Finite-side extremes compare
SAT and SP+bounded allowance directly; no overflowing SAT−SP rewrite is invented.

## Sources and named variants

Primary public Addendum p5.16.14.5/.6a, Table.7 and the FC13 row on physicalPDFpage13/
printed11 establish source inputs, operators, state and averaging/control context. Its full
bytes freshly match registeredSHA4f85b9cf96234af2ddf65ee4c223feec6a19701edcf36b5af94819d7a08189f8.
The earlier u witness is explicitly edition-scoped. Original teaching prose reproduces no
licensed table or clause. No full-guideline or instrument-certification claim is made.

Pinned OpenFDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook, cookbook, registry
and `sat_high_fault.sql` were read independently. Registry FC13-SAT-HIGH (aliasFC13) supplies SAT allowance0.638888889K, full command90%, damper minimum5%/full90%, and confirmation600s. Native sat_high_fault.sql uses registry-rendered placeholders and current SAT; the notebook equation is symbolic and supplies no numeric defaults. Cookbook fc13 has a separate sat_err fallback0.638889K when no primary/alias value is supplied, and EPS_TEMP_PARAM also defaults0.638889; its normalized full-command fallback0.9 represents90%. The damper endpoint gate remains a variant; no fan/valve-error subtraction appears. Registered defaults, catalog parameter defaults and empty-parameter function fallbacks are not asserted identical.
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

All82 cases were literal hand-authored inputs, arrays and duration totals before native
FC13 code. All seven kinds, exact boundaries, current/mean distinctions, known/unknown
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

Parameter overrides: `{"confirmationSeconds": 120, "supplyAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | discharge_air_temperature=30; discharge_air_temperature_setpoint=20; cooling_valve_position_command=100; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | discharge_air_temperature=30; discharge_air_temperature_setpoint=20; cooling_valve_position_command=100; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | discharge_air_temperature=30; discharge_air_temperature_setpoint=20; cooling_valve_position_command=100; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | discharge_air_temperature=30; discharge_air_temperature_setpoint=20; cooling_valve_position_command=100; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
