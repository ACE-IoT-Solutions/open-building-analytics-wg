# Open-FDD FC1: faithful SQL screening variant

The primary witness is `fc1_duct_static_low.sql` at Open-FDD commit
16b34032255f76fc4ff527c094c1b63f6f7085bd, SHA256
248466ca4b47bfb4ae5ca37367ca271dafb57f5641d6d524be621d575fa850ee.
The source catalog and renderer are pinned separately in the profile evidence.
This is an original teaching crosswalk, not copied standard text or a claim of
universal Guideline 36 compliance.

## Current measurements and precise controls

With current own-AHU pressure P and target Psp in Pa, current fan-speed command V
in percent, the source predicate is P < Psp−eP AND V >=100−eV. Both comparisons
are literal: pressure equality is healthy; command equality passes the full-fan
condition. Pressure is not averaged by this template. The speed command is not
the binary fan start/stop command and is not substituted for run proof.

The SQL catalog defaults are eP=29.8608 Pa and eV=13 percentage points. Thus the
source near-full threshold is 87%, not the canonical G36 variant's threshold.
Confirmation defaults 300 s, adapted to source confirm_min=5. The source fixes
mode delay 10 min, startup delay 0, maximum held gap 1 h and sample running floor 5%.
The declared poll cadence defaults 300 s, so the mode window spans two rows.
Its available partial beginning is accepted; it is not a ten-minute elapsed
startup or latest served-group mode-change timer. No commissioning override or
synthetic deadline observations are added.

Own nonnull fan status takes precedence over start/stop command; otherwise the
command supplies proof, and both absent means unknown. The resolved model
operating_status is separate, with an explicit requireRunProof control. Turning
that control off does not supply missing own-fan evidence. A source inline comment
about using status for the full-load test is stale: executable SQL uses the speed
command. The actual column/operator controls the attributed primary variant.

Required card roles are column shape, not a nonnull sensor-quality gate. SQL
CASE maps a missing pressure comparison to raw false. Held time remains source
covered even when a required observation is missing; a source PASS therefore
does not establish complete pressure evidence or healthy equipment.

## Worked hand derivation

At offsets 0,300,600 s, choose P 200 Pa, Psp 250 Pa, V 100%, own status 1 and resolved
proof 1. Then 200 <250−29.8608 and100>=100−13. The partial mode row window passes
at the first sample. Forward held durations are 300,300,0 s; the source true-streak
sums are 300,600,600 s. Confirmation 300 labels all three rows true, including the
first interval. Fault/covered/active time is 600 s, with no final held tail.

For NUMERIC division, 600.000000/3600.0 uses result scale 20. Each hours field is
`0.16666666666666666667`. The source percentage uses 100.0*600/600 before any
hours conversion; its scale 16 output is `100.0000000000000000`. The common
counters are projected directly from source-suppressed exact microsecond totals,
not those rounded hours multiplied back to seconds.

The microsecond case separately uses explicit confirmation 0 and source offsets
0,1,2 µs at a modern epoch. Exact held ticks are 1,1,0, so total 2 µs is retained.
The exact quotient is 1/1800000000 h, rounded at scale 28 to
`0.0000000005555555555555555556`. Large epoch f64 subtraction is not substituted
for PostgreSQL timestamp differences. These literal values follow the approved
primitive number/clock contract; no FDD kernel or numerical AST generated them.

## Variant crosswalk

Canonical `g36.mzvav.fc01` has its own public-source basis, smoothing, elapsed
holdoff, group-mode suppression and bounded test controls. Its missing predicate
evidence is unknown. This Open-FDD variant instead preserves current pressure,
row-count restart guard, forward-confirmation labels, source CASE behavior and
nullable exact decimal sourceSummary. These algorithms remain distinct IDs.

The paired cookbook function exists, but direct fc1 execution is not the whole
pandas runner: operational gating, alias normalization and proof/sample-floor
handling live outside the function. The registry points to fc1; its independent
counterpart is evidence to compare later, not a substitute for the primary SQL
or an authority to silently normalize this profile toward canonical G36.

## Independent pre-native cases and review boundary

Twenty-eight literal cases cover all seven required kinds plus pressure and fan
boundaries, source forward confirmation, row restart, proof absence/disable,
covered greater than active, empty/single histories, microsecond intervals and
missing evidence breaking a streak, each required sensor column null, own-status fallback, resolved-proof absence and exact/below running-sample floors and exact/one-microsecond-above maximum gaps and both directions of the mixed NUMERIC/float8 boundary. Every expected flag, counter and decimal
sourceSummary value was specified from hand arithmetic before any source-profile
FDD predicate implementation. Schema/type/presentation tooling does not evaluate
faults. Existing 1005 canonical expected files are unchanged.

These cases and draft card require independent source/arithmetic review before
any new native source-profile kernel. No native implementation or deployed page
is claimed here. Next checks are qualified bindings, effective source literals,
current observations and source-versus-canonical timing/coverage differences.

## Hand discriminators for mixed SQL numerical types

In sensor-float8-subtraction, Psp0.3 is float8 and the allowance literal0.1
coerces before subtraction. The exact binary64 operand fractions subtract to
7205759403792793/2^55, the supplied P0.19999999999999998. Equality is not a
fault. Replacing sensor arithmetic by exact decimal0.3−0.1 would be incorrect.

In parameter-numeric-fan-threshold, literal13.000000000000021 remains NUMERIC
in100−literal. Its exact decimal threshold86.999999999999979 casts to the
float8 immediately below87. Supplied speed is two float8 steps below87, so
its>=test is false. Computing100−f64(parameter) instead lands exactly halfway
between those two values and rounds to the lower even significand, wrongly
passing equality. The per-case basis gives exact powers-of-two derivation. No
private codec or FDD implementation generated either expected result.
