# OA-1: read the mixing-box screen as a source aggregate

This draft describes the exact Open-FDD PostgreSQL procedure at commit16b34032.
Every public language/profile capability is unavailable. Private hand/source
comparisons are evidence for the stated scope, not a released API, human or
organization endorsement, ventilation adequacy claim or commissioned control.

MAT, RAT and intake OAT must describe the actual mixed, return and outdoor streams
of one qualified mixing box, in Celsius. MAT is not supply-air temperature and
intake OAT is not a weather observation. Sensor location, calibration, incomplete
mixing and intervening fan/coil heat can invalidate the physical interpretation.
The synthetic examples explicitly assume their stations; they do not qualify a
site. Fan status/command belong to the same equipment. operating_status is an
explicitly resolved proof with provenance; the evaluator does not infer topology,
feeding equipment, occupied state or running from temperatures.

When outdoor and return temperatures are sufficiently separated, the source uses
100*(MAT-RAT)/(OAT-RAT), without clamping negative or above100% estimates. Separation
must be strictly greater than the guard. Equality stops the comparison. This is
screening logic: a numerically small estimate may deserve investigation, but does
not by itself prove low delivered outdoor airflow or a building requirement.

The threshold has three source branches. An unbound/NULL/out-of-range bound minimum
uses the fallback15% without subtracting margin. A bound0 means a NULL threshold.
A positive bound minimum uses max(minimum-margin,0). Source minimum is percent,
not a0..1 fraction; margin is percentage points. A NULL/zero threshold is not an
earlier arithmetic gate. The fraction arguments can still overflow/underflow and
refuse after proof/fan/startup/missing/separation checks. Eleven separately frozen
source controls verify that distinction, including strict equality at zero-floor.

Fan status, when nonNULL, wins over command even when status is0. Command fills
only a NULL status. The source on threshold is strict>.05. With proof required,
per-row NULL/low operating_status suppresses the comparison. Globally allNULL
proof skips the group; globally unknown status and command also skip even with
proof disabled. One known0 prevents this global missing-data skip without proving
running. Required columns missing from the declared binding refuse; present NULL
samples retain the literal source CASE behavior. Unbound optionals are declared
explicitly and materialized as NULL by this profile adapter.

Startup is a fixed600seconds translated into a ROWS count from declared poll:
max(1,ceil(600/pollSeconds)) consecutive fan-on rows, current row included. At
300seconds that means two rows, not600elapsed seconds. A long timestamp gap does
not reset this earlier ROWS window. Confirmation is different: accepted forward
holds are positive and at most3600seconds, last row has no hold, and long gaps
break the confirmation streak. The source adds the current hold before checking
the delay and counts the whole interval that reaches it. It is retrospective
batch labeling, not a real-time alarm/actuation promise.

Covered time includes accepted holds even during startup/off/missing-temperature/
separation/no-minimum comparisons. Active time uses resolved proof and known fan
presence, and can include known fan-off time. Fault percentage uses the original
active denominator. Neither counter is sensor completeness. Global skip returns
NULLfault/pct with literal0.0covered/active; an empty input has no group instead.
Zero fault must not be called healthy, assessed ventilation or a per-row false.

The public contract is Level1 aggregate only: profile/equipment identity and the
five original source columns. Decimal fields stay exact source strings including
scale, or NULL. There is no public raw/confirmed/state array to plot. Aggregate
hours/percentage cannot reconstruct true/false/unknown samples. Any later series
contract needs independent sample authority and its own version/admission.

Canonical controls and the source-tuner object are separate. Canonical seconds
are divided by60 in binary64 before the source multiplies minutes by60; tiny
values can round to0. Original confirm_min is minutes, not registry confirm_seconds.
The old require_operational_gate alias is popped; the new name wins and discarded
old values are not validated. Ordered source errors retain renderer precedence.
Retired startup/coverage controls remain refused; the source runtime coverage-floor
constant is unused by OA-1. None of this introduces a hidden user timer.

The101-case membership includes the seven minimum kinds and additional source
branches. Exact source arithmetic/rationals preceded original SQL comparisons;
first source raw bytes and disagreements are preserved. A draft CSV-null projection
bug was corrected only from the pinned COPY NULL '\N' witness, keeping its first
failed comparison and original expected/source bytes. Agent source/artifact reviews
are bounded technical reviews; no human reviewer is invented in this draft card.

ECON-4 is a source near-duplicate with its own context. This SQL adoption does not
assert parity with the upstream pandas/notebook variant or absorb that rule.
The fixed-six and SZVAV scopes/obligations remain unchanged. Code is MIT; original
teaching prose/figures are CC BY4.0; original upstream/PostgreSQL terms are retained.
