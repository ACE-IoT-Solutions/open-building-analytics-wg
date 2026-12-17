# CHW-1: an exact chilled-water screening aggregate

## 1. Purpose

This educational reference screens a low measured chilled-water temperature rise.
It supplies an investigation clue, not commissioned controls or a diagnosis of a
specific component. Qualified Python and Rust profiles expose this aggregate;
global rule interfaces and other language profiles remain unavailable.

## 2. Source and review scope

The source is Open-FDD Git 16b34032255f76fc4ff527c094c1b63f6f7085bd,
`sql/fdd/postgres/rules/chw1_low_dt.sql`, lines 1–144, with its pinned renderer and
tuners. The source packet retains 67 independently prepared observations and their
first PostgreSQL 17.12 outputs. The public closed corpus projects 66 observations;
the missing-source-column SQL error remains private source evidence. Agent review
is bounded source review, not human or organization endorsement.

## 3. Physical boundary

Bind the supply temperature leaving and return temperature entering the same
explicit analysis boundary. Record both stations and the qualified hardware
identity. The drawing does not infer pump/chiller port order, a condenser loop,
feeder membership, bypass topology or a served load.

## 4. Roles and units

Canonical absolute temperatures are K, current A, power W and volume flow m3/s.
The exact source-unit adapter instead declares °C, A, kW and L/s. Numeric proof
roles remain numbers, not Boolean points or percentages. The new numeric
`chilled_water_screening_pump_command` is distinct from the upstream Boolean
`chilled_water_pump_command`; the source JSON key keeps its original spelling.

## 5. Parameters

The canonical card gives SI teaching defaults. The raw profile accepts the
explicit source-tuner adapter: `min_dt`, `confirm_min`, `require_run_proof` and
`pollSeconds`. It does not silently accept the teaching parameter names. The new
run-proof name supersedes its legacy alias before validation; override insertion
order and rejected retired controls remain part of the documented adapter.

## 6. Physical proof

The first known proof in priority order wins: pump status, chiller status,
current, power, flow, pump command, resolved status. A known off value prevents a
lower-priority on value from rescuing the row. These are logical evidence inputs;
they are not additional ports in the physical schematic.

## 7. Startup and lazy evaluation

Startup requires `max(1, ceil(900 / pollSeconds))` consecutive on observations.
It counts rows and does not reset merely because clocks have a long gap. The
resolved gate, missing temperatures, physical proof and startup precede the
source subtraction. Arithmetic that would overflow in an ineligible row is not
eagerly evaluated.

## 8. Temperature comparison

Only after the preceding branches does the source compute return minus supply
and test whether it is strictly below `min_dt`. Equality is not a fault. Missing
temperatures do not become zero. Celsius source cells and Kelvin canonical cells
are distinct declared adapters, not an assertion of universal numerical parity.

## 9. Clocks, holds and confirmation

Clocks are unique UTC microsecond instants. Source-history input groups and sorts
clocks per source key; a bound series must already increase. A row owns its
positive forward interval only through 3600 seconds; the final row owns zero.
A following longer gap resets the fault streak. Confirmation includes the current
hold and compares with the actual rendered `confirm_min * 60` source literal.

## 10. NULL identities and aggregate meaning

The nullable source key and the nonblank qualified hardware identity are separate.
NULL, empty text and the text `null` are distinct groups. Original SQL NULL
correlation prevents a NULL source key from matching its own proof override.
Active time follows resolved proof independently of physical startup. Covered
and active counters are source counters, not sensor completeness grades.

## 11. Exact output and worked example

Output is aggregate-only Level 1: exact decimal strings or null, with no fabricated
sample raw/confirmed states. Six observations 300 seconds apart, supply 6°C,
return 7°C and pump/resolved proof 1 admit the third on row after startup.
The crossing row's hold completes the 900-second fault confirmation. Fault time
is 300 seconds, covered and active time are 1500 seconds, and the percentage is
20%. The last row contributes no hold. Frozen source decimal texts determine
wire representation; this prose does not replace them.

## 12. Independent examples and limitations

The 66 literal requests and complete expected envelopes cover all seven minimum
vector kinds, including two original-source overflow refusals. The source packet
also preserves batch isolation, nullable keys, binary64 staging, microsecond and
NUMERIC-scale controls. Pandas has different proof, quality and output behavior;
its equivalence is not claimed. Duplicate clocks are refused rather than assigned
an invented deterministic source ordering.

## 13. Availability and next checks

Python and Rust expose the qualified profile through their installed package
and extracted native CLI routes. All six global rule interfaces remain
unavailable, as do profiles for other languages. The qualification covers this
exact aggregate and its pinned physical artifact gates; it does not admit other
interfaces, prove commissioned controls or establish Pandas equivalence.

## 14. Attribution and use

Pinned Open-FDD witnesses retain their original MIT terms. Native code is MIT;
this original prose and the accompanying figures are CC BY 4.0. No licensed
ASHRAE text or figure is reproduced. Check physical bindings, sensor calibration
and site context before interpreting a screening result.
