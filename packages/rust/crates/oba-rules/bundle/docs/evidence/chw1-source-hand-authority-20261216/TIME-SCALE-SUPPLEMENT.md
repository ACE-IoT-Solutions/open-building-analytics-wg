# Independent microsecond and NUMERIC-scale supplement

Requested after original-source checkpoint `82fb0996`, before any native candidate.
This additive packet changes none of the original 35/8/7/8 hand files or 57 completed
source observations. No new source query has run. `_generated/time-scale/hand.json`
and its per-case raw inputs/rational expectations are frozen before review.

All physical values remain supply 6/return 7, pump 1, resolved 1. Nominal poll 300 is the
startup-row parameter; actual timestamps may be irregular. Startup is therefore
three consecutive on observations even for these arithmetic stress histories.
The fixtures are not assertions that year 1/9999 equipment existed or that a real
plant samples every microsecond. No extra interval>=poll rule is invented.

| Control | Eligible holds and hand result |
| --- | --- |
| positive-one-us-confirm-zero | Five observations at offsets 0–4us; four 1us holds. Raw 00111, confirmed 00111, fault 2us/covered 4us=50%. |
| confirm-six-tenths-us | confirm_min 1e-8 gives nominal 0.6us after source *60, safely below 1us even allowing binary64 rounding. Same fault 2/4us=50%. |
| confirm-one-point-two-us | confirm_min 2e-8 gives nominal 1.2us, safely between 1us and 2us. First eligible 1us fails, next cumulative 2us passes and contributes 1us: 25%. |
| gap-exact-hour-microsecond-origin | Row 2 hold 3,600,000,000us equals max gap and counts whole; following 1us+1us also fault. Fault 3,600,000,002us / covered 3,600,000,004us. |
| gap-one-hour-plus-one-us | Corresponding hold 3,600,000,001us is excluded and breaks confirmation. Fault 0 / covered 4us. |
| gap-breaks-one-us-prefix | Before the long gap, fault prefix 1us is below 1.2us. After gap, first 1us must fail again; next two 1us holds fault. Fault 2/covered 6us=100/3%. |
| fractional-current-origin | Translate the 1.2us-threshold pattern to 2026-01-01T00:00:00.123456Z; fault 1/4us=25%. |
| pre-epoch-crossing-origin | Start 1969-12-31T23:59:59.999998Z and cross Unix epoch with 1us steps; identical 1/4us. |
| wide-past-fractional-origin | Start 0001-01-01T00:00:00.123456Z; same 1us differences and 1/4us. Float epoch coordinates cannot safely represent all distinctions. |
| wide-future-fractional-origin | Start 9999-12-31T23:59:59.123456Z; same 1us differences and 1/4us, with no year overflow. |

All hours are exact reduced rational microseconds/3,600,000,000. Percent is the
exact declared ratio of fault/active microseconds. Exact PostgreSQL decimal wire
and scale are intentionally pending the separately authorized FIRST source probe;
no decimal strings are manufactured from a candidate or native NUMERIC helper.
Tiny confirmation values test opposite sides of 1us, not an unproved exact decimal/
binary64 equality. Original renderer arguments and rendered product must be retained
when the source probe is approved.

`freeze_time_scale.py` materializes declared literals and simple rational arithmetic
only. It never imports a detector/upstream module or computes a predicate from
input values. Static Ruff/format and literal counter/mask consistency passed;
original hand pins remain exact. Authored materializer is 215 lines. Wide-clock
execution must verify binary timestamp storage/UTC microseconds as well as the
existing float8send input checks; do not pass after silently collapsing times.

Root arithmetic/source review and explicit FIRST-probe GO are required before
new original SELECT execution. Existing 57 must not be replayed. Candidate,
capability, schema/public API and global report changes remain held.
