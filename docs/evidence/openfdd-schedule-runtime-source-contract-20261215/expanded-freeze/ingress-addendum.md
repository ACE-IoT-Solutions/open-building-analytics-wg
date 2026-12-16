# Proposed adapter refusal identity and parsing order

This addendum refines the closed contract; it does not change the original rule predicates.
Strict JSON decoding occurs before object validation. Bare NaN/Infinity tokens fail
`request_shape`, path empty, message `Request must be strict JSON.` A valid JSON number
`1e309` reaches numeric cell validation and fails `value` at its cell pointer. No permissive
parser may silently turn either into NULL. Strings remain valid only for occupancy cells.

Errors in answers freeze `{kind,path,message}` exactly. Failure response `profile` is the
known profile constant even for an invalid supplied profile. `ruleId` echoes a supplied
string (including an unknown ID); if no string was supplied it is null. No source summary
or partial trace accompanies an adapter refusal. These are proposed adapter decisions,
not claims that upstream implements these messages or domain limits.

After JSON decoding, validate object/key/profile/rule shape, equipment, timestamp array,
columns and cells, parameters, then pollSeconds; execute source only after admission.
Within each phase, use the order documented in contract.md, unknown members in lexical
order, role names in lexical order and array indexes ascending. Check an array's length
before any of its cells. Thus a bad timestamp defeats simultaneous bad column and tuner;
a wrong-length numeric column defeats its bad cell and simultaneous unknown tuner.

Years0001..9999, UTC `Z` and exact microseconds are proposed protocol domain limits.
Extra fractional digits after the sixth are accepted if all arezero, regardless of count;
for example `.000000000Z` is precisely `.000000Z`. A nonzero seventh decimal is refused,
even though PostgreSQL itself can round it. Same-equipment duplicate ordering has no
source tie breaker for LEAD/LAG/ROWS and is refused; identical instants across equipment
or sites remain valid in separate independent requests. Source itself can execute ties.

Every actual registry tuner endpoint is inclusive, finite-only and Boolean-free. Slider
step is not enforced. A source registry count tuner may be fractional; min_on_seconds may
be fractional too. Unknown global gate, current-as-MOTOR proof and feeder proof are refused
as unknown parameters/columns rather than silently ignored. Source fixed constants remain
fixed. Do not apply commissioned-control assumptions to reject otherwise finite source
status duties or clamp them before SHORT-CYCLE's documented clamp.

`source_execution` is permitted only for an actual governing source failure, or an explicitly
identified unqualified path that remains a failure to support this profile. It cannot turn
a successful source fixture into an accepted parity result. In particular, the pinned
source handles string occupancy NaN/Infinity; a candidate's unsupported-string refusal
would fail those success expectations. This addendum does not create an implementation.
