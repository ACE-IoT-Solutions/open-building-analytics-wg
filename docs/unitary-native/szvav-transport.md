# SZVAV native transport v1: source freeze; independent review required

This source-only contract proposes `oba-unitary-szvav-json-v1` for the fourteen
canonical IDs g36.szvav.fc02 through fc15. FC01 is unused. No capability is admitted.
These are educational reference screening rules, not commissioned controls.
The science policy remains oba-g36-fcu-sz-60s-v1. Original cards, vectors and source
witnesses remain immutable. This packet contains no native detector or detector answers.

## Explicit reuse and limits

The FCU transport's Public boundary and exact request, Strict lexical and numerical
ingress, and Clock, structure and refusal precedence sections apply with family
szvav, the transport identity above, and the differences below. This is explicit
OBA reuse of JSON, clock and numerical policy; it is not an ASHRAE ABI requirement.
Use the local SZ schemas/error-policy. Required root keys and order are identical.
No supplied-state root field exists in this proposed derived-only ABI. Existing
qualified supplied-state fixtures remain the legacy C7 variant, as an explicit versioned transport restriction.

Registry definitions are a literal fourteen-record selection. Their exact ordered
expressions, roles, parameters, allowedStates, source locators and structural flags
apply. Parameter names/bounds/defaults are selected per rule; the vector shorthand
allMeasurementWindowSeconds is refused. Separate windows accept only selected held-
mean columnSymbols, default300s independently; FC04 accepts an empty map only.
FC06 station without MAT permits the M bank key but does not manufacture its data.
The native-author packet excludes worked fixtures and expected values.

## Binding and scientific differences

Use existing unitary-binding schema, family szvav. Hardware ID equals equipmentId.
Heating/cooling installed flags agree with their tagged coils. Require MATInstalled
explicitly for conditions whose structure or branch depends on MAT. Physical
absence gives structural omission, not a row hole. FC07 requires heating; FC13/14
cooling; FC15 heating. FC02/03/05/08/10/12 require MAT. Predicate channels need not
exist when the whole condition is structurally unavailable.

Require commonOA topology with explicit damperColumn and current minimumEndpoint
column. Both are finite current percentages0..100, never means. Commands from own
installed coils are percentages0..100; absent coils are structurally inactive.
Given complete valid evidence, evaluate all state matches: heating at minimum OA;
free cooling strictly between minimum and100 with heating/cooling inactive;
mechanical cooling at100 with heating inactive; mechanical cooling at minimum
with heating inactive. The heating match requires H>0 and C=0; mechanical matches
require C>0. One match yields state1..4 in that order; none yields known-other5;
multiple matches yield unknown/ambiguous_state, including minimum=100 overlap.
Invalid installed command takes priority (heating then cooling), then bad damper,
then bad endpoint; null command/damper uses missing_command, otherwise
invalid_command; endpoint uses missing_endpoint/invalid_endpoint. Derive state
independently of proof, suppression and mode. Structural omission uses the reviewed
structural_unavailable no-fold diagnostic. These diagnostic spellings are original
OBA projection choices requiring independent review.

Registry S/M/R/O/SP/CSP symbols remain literal columns. H/C resolve installed command
bindings. CSP is the separate cooling target; SP is heating/economizer target.
Never alias the targets. FC14 binds CE/CL through referenceStations.enteringColumn/
leavingColumn, with own cooling path physically qualified; FC15 similarly HE/HL for
own heating path. No automatic MAT/SAT pair. Effective includedFanRise must equal
the pair's includedFanRiseK. Sensor-error parameters are selected explicit registry
parameters; the free text sensorErrors documents their installation provenance and
cannot itself supply a numeric allowance. Outdoor-reference qualification documents
local/shared scope; explicit eO must match the selected installation allowance.
Require referenceStations for the selected coil path; validate all provided shape,
types and identifiers, including distinct entering/leaving channels. Never infer
sensor identity or exact coil ports from labels. For every selected O bank require
outdoorTemperatureReference explicitly; eO equals nominalAllowanceK, including the
effective default. Nonstandard allowance needs an explicit numeric value and nonempty
provenance/assumption in existing reviewed schema fields. This is caller-declared
qualification, not commissioned approval; commissionedFixtureOverride is provenance
only and never bypasses equality or numeric checks.

FC06 requires explicit method thermalRatio or airflowStation, totalFlow and active
minimum demand. Thermal requires structural MAT; station requires outdoorFlowStation.
No method fallback. Thermal current (R-M)/(R-O) and station current OA/total each
multiply by100; minimum fraction is100*(active minimum/total). Derived total is
(design cooling flow*current fan speed)/MaxCoolSpeed, without clamping. Require
positive finite total, positive max speed/design flow and nonnegative active demand;
finite fractions may exceed100. Shared averaged R/O separation guard must be true.
Distance branch uses independent R/M/O means. False guard is input_ineligible,
unknown guard unknown. True OR unknown is true; false OR unknown remains unknown.
Station without structural MAT retains unavailable distance branch: it cannot
establish healthy from station false. Branch-local failure cannot erase another
known-true branch. Preserve ordered registry arithmetic and finite projection.

Distinct physical role channels cannot collide; repeated use of the same explicitly
qualified physical role may share. Proof, suppression, served mode, command and
minimum endpoint remain different channels. Unknown scalar columns are inert.

## Operational fold and response

The FCU science contract's Independent measurement banks, Mode/test controls and
confirmation, Transition condition, and Alarm suppression and summary sections
explicitly supply shared C7 policy, replacing FCU state range with1..5 and FC01
transition identity with SZ FC04. Predicate equations/applicability come only from
SZ registry. SZ adds structural_branch_unavailable and input_ineligible to reason
precedence between missing_required_input and mode_delay. Branch reasons arise
only from genuinely unresolved reportable branches. Full-hour readiness, suppression,
proof reset, off-grid refusal and zero-duration final-row rules are unchanged.

The FCU v3 diagnostic document supplies mean/raw/segment/summary projection with
those SZ reasons and state vocabulary above. Preserve original legacy diagnostic
spellings as variant legacy-c7; never rewrite old expected bytes to match native-v1.
Success carries the full result, original-row trace and held segments; error carries
only transportId, policyId, ruleId and the closed code/path/message object. Arrays
retain original row count; cuts appear only in segments. Local schemas close shape;
lexical/domain/identity checks additionally apply.

Control-time moving-bank reevaluation from FCU amendment v4 is explicitly adopted
as original OBA SZ operational resolution and versioned native-v1 diagnostics. Only test start/end and mode expiry
can cut eligible60s intervals. Hold original normalized current evidence/validity;
recompute bank horizons at actual cuts without new sensor samples or transitions.
No cuts across gaps or for confirmation/window completion alone. No full native
expected-math projection or author freeze is authorized before protocol review.
