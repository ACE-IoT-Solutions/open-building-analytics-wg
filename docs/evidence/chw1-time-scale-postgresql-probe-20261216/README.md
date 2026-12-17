# CHW-1 first time/scale source observations

Frozen hand checkpoint `3550aa6f`, hand SHA-256
`30f90c2a87d392d8e715f8025cc75c22a6ca0e6832ce7d79850621b08c7a1b6c`.
The exact original Open-FDD renderer and CHW-1 SELECT at
`16b34032255f76fc4ff527c094c1b63f6f7085bd` ran ten new logical queries,
executed as **first five, then separately resumed last five**. None of the original
57 observations or first five queries was replayed. No candidate or pandas ran;
no live card/schema/registry/capability or global report changed.

All ten complete source aggregate rows match the immutable hand rationals under
the reviewed comparison policy. Positive 1us holds, confirmation thresholds on
either side of 1us, exact-hour versus hour-plus-1us gaps, confirmation reset, and
fractional origins in 1969, 2026, year 1 and year 9999 are covered. Each staged
clock was checked against integer-derived PostgreSQL timestamp_send bytes, and
every numeric cell against float8send bytes following explicit COPY BINARY.
Original NUMERIC strings, output types and the actual renderer confirmation
product literals remain unchanged and separately indexed as oracle observations.

## First failures and offline correction

An initial harness SyntaxError in a metadata SQL string occurred before any module,
renderer, data or query execution. Its driver/log/receipt remain preserved. The
corrected harness executed four matching cases and the fifth original SELECT,
then stopped: its comparer incorrectly demanded at least 16 fractional decimal
places for a division. The fifth source output was mathematically correct zero,
with fault_pct text `0.000000000000`. The original false receipt and raw output
were retained, not rewritten to success.

Root approved an offline correction: a zero hand rational requires exact numeric
zero without a minimum scale. A nonzero hand rational requires nonzero output and,
for division, at least 16 significant digits including retained trailing zeros.
Exact rational rounding at the observed decimal scale remains checked, with
half-away-from-zero rounding. A standalone stdlib-only comparer revalidated the
saved first five bodies without importing a renderer/database/candidate. Only then
did a distinct driver execute the five previously unexecuted cases, once; all
passed. The archive retains both comparer versions and all first logs.

The earlier 57-query evidence README's statement about 16 decimal places describes
its original comparer, rather than a universal PostgreSQL promise. Those source
bytes, outcomes and receipts remain unchanged; these new observations establish
why the corrected significant-digit policy is needed.

## PostgreSQL scale basis

The attributed, hashed source witness uses official PostgreSQL `REL_17_12`
[numeric.c](https://github.com/postgres/postgres/blob/REL_17_12/src/backend/utils/adt/numeric.c#L9831)
and [numeric.h](https://github.com/postgres/postgres/blob/REL_17_12/src/include/utils/numeric.h#L53),
retained with COPYRIGHT. `select_div_scale` obtains the normalized base-10000
weights and leading digits of the operands; zero defaults to weight/digit zero.
It estimates quotient weight as operand-weight difference, subtracting one when
the numerator's first digit is no greater than the denominator's. The preliminary
scale is 16 minus four times that quotient weight, then raised to both operands'
display scales and zero, and clamped to maximum display scale 1000. It targets
significant precision, rather than a fixed number of fractional places. This is
source-based justification, not a fitted rule from the ten results. Exact decimal
wire portability is still not claimed by rational agreement alone.

## Custody and scope

Both source sessions used PostgreSQL 17.12, the retained owned UTF8/C database,
UTC, pg_temp/pg_catalog, TEMP history and per-case/final rollback. Both verified
all 116 original source bodies unchanged and zero public objects afterward. The
three loaded original renderer modules are pinned. The original exact-source
closure is also available in the immutable 57-query archive; no source fallback
or new upstream implementation was substituted.

`_generated/oracle-derived-index.json` binds each of ten logical cases to the
original raw input/hand record, SQL, renderer arguments/product, bit proof and
complete response hashes. `_generated/first5-and-resumed5-original-probes.tar.gz`
is SHA-256 `619ffaeb76d9add4d6dd087ea5360bc33636d21c59179f6ef8b3e0ce2679cb36`:
109,652 compressed bytes; 91 unique safe regular members; 642,867 uncompressed
bytes. Every member was reread against `_generated/manifest.json`. Root's hand
and original-57 archive review receipts are included verbatim. Generated retained
third-party source and full scientific wires are intentionally kept under
`_generated`; their bytes must not be shortened to meet authored-source limits.

This source-only supplement does not qualify a native implementation, public
transport, capability, package, browser, or timing budget. Public contract and
private implementation review remain separate next steps.
