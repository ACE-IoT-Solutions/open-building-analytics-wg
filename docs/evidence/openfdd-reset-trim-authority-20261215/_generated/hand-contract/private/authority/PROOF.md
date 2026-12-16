# Additive independent numeric authority, 2026-12-15

CLEAR for source-derived numeric summary text under the fixed PostgreSQL17.12
profile and for an original RESET percent operation-order discriminator. No SQL,
upstream FDD module, detector, native candidate, runner or fixture serializer ran.
Fraction/integer/IEEE calculators were used solely for numeric primitive arithmetic.
The previous hand/source files and both previous review directories remain unchanged.
No physical card, adoption, pandas equivalence or implementation is established.

## Pinned authority

GitHub connector fetch resolved REL_17_12 to commit
702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85 (Stamp17.12). Files were then fetched
using that commit, not a moving branch. pg/source-metadata.json records paths,
Git blob SHA, SHA256 and line counts; every saved Git blob was verified against
its fetched identity. Sources are retained here only as isolated proof witnesses.
[PostgreSQL17.12 commit](https://github.com/postgres/postgres/commit/702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85).
Original OpenFDD source hashes remain exactly those in the earlier source review.

Source line references below are relative to the pinned PG repository; the same
basename is in pg/. The requested Python primitive path has moved in current main:
packages/python/src/open_building_analytics/openfdd_profile/_codec/numeric.py.
It and packages/rust/crates/oba-rules/src/openfdd_profile/numeric.rs were inspected
read-only. Both retain a coefficient/display scale, sum by maximum scale, multiply
with sum of scales, and implement the same weight/firstdigit division-scale rule.
They support the derivation; neither is treated as independent oracle authority.

## Summary type and display proof

1. EXTRACT(EPOCH FROM interval) is NUMERIC: pg_proc.dat:2373-2376 registers
   extract_interval returning numeric. timestamp.c:6087-6125 computes interval
   epoch using integer microseconds and calls int64_div_fast_to_numeric(val,6).
   numeric.c:4326-4403 explicitly sets result.dscale=6. Therefore a valid held
   interval has exact seconds with display scale6, including integral seconds.
   The SQL held-seconds exceptional branch is literal0.0, scale1, not EXTRACT.
2. CASE chooses a common NUMERIC type without adding a numeric typmod or rounding
   every arm to one scale. parse_coerce.c:1330-1465 selects the common type. Thus
   a chosen valid hold retains6 and a chosen zero branch retains1. Subsequent
   fault/active CASE chooses held_seconds or literal0.0. SUM(numeric) is registered
   in pg_aggregate.dat:85-91 and uses numeric_sum; numeric.c:6217-6245 finalizes
   the accumulator. accum_sum_rescale:12228-12229 retains maximum input dscale;
   accum_sum_final uses that scale on both parts before add/strip. Strip removes
   storage zero digits, not dscale. For these relations a nonempty sum is numeric
   zero even when all holds are zero; SUM has no inputs only for no group/input.
3. Numeric division calls select_div_scale then div_var(round=true), numeric.c:
   3248-3267. With normalized base10000 weights w and first digits f, zero uses
   (0,0). qweight=wN-wD-(fN<=fD). The result scale is
   min(1000,max(16-4*qweight,scaleN,scaleD,0)) (9831-9890; numeric.h:35,43-53).
   This is an estimator using first base10000 digits, not floor(log10(quotient)).
   round_var performs decimal nearest rounding with ties away from zero; source
   numeric.c:11805-11925 contains round_var.
4. The hour denominator3600.0 has scale1. A source summary hour sum has scale6
   if it selects any valid hold; otherwise scale1. All approved total magnitudes
   need division scale16 or20, so these smaller input scales do not affect the
   resulting hour text. A zero numerator has qweight=-1 versus denominator3600,
   so computed zero hours display20 digits. Exactly3600/3600 also uses20 digits
   because equality of firstdigits decrements qweight;4500/3600 uses16 digits.
5. Percent first multiplies fault seconds by numeric100.0 (scale1), so product
   scale is sum_scale+1 (numeric.c:3127). It then divides by active seconds,
   keeping the explicit SQL order. Never compute rounded hours first or replace
   numerator multiplication/division with an alternate association. The normal
   denominator is NULLIF(active_sum,0.0). If zero, division NULL and COALESCE
   picks the literal0.0 at scale1. Otherwise percent follows division scale,
   even for computed zero. A positive denominator<=8100 with zero numerator
   gives20 digits in the frozen cases; larger general inputs can differ.
6. numeric_out calls get_str_from_var (numeric.c:814-838), which uses dscale
   and prints exactly that many fractional digits, padding zeros (7548-7675).
   It does not strip trailing displayed zeros. SQL NULL remains typed NULL.
   The outer global no-proof CASE picks explicit literals for coverage/active:
   (NULL,0.0,0.0,NULL). CASE does not promote those chosen literal zeros to the
   division result's runtime display scale. A singleton non-skip instead has
   computed20-place hour zeros and literal0.0 percent. Empty relation has no row.

The complete additive summary-authority.md enumerates source arithmetic for the
approved hand-duration totals, including computed zero and fallback zero, reduced
fractions, integers, repeating fractions, equal numerator/denominator, firstdigit
scale transitions and global skip. summary-arithmetic.json is only the same pure
arithmetic table. It is not a machine history fixture or detector result.

## RESET mixed numeric/double operation proof

The original SQL line37 contains `(RESET_SLOPE /100.0)*(OAT -REF_OAT)` before
adding REF_SAT and subtracting the result from SAT. The history roles are DOUBLE
PRECISION. Numeric/numeric division operator is pg_operator.dat:2112-2114.
float8 +/-/* operators are606-617. pg_cast.dat:79-80 makes numeric->float8
implicit, while float8->numeric at69-70 is assignment-only; hence mixed arithmetic
uses float8, after the numeric division is computed. numeric_float8 routes through
numeric_out then float8in (numeric.c:4650-4673). float8in uses strtod
(float.c:410). Float +/-/* are distinct operations (float.c:763-790 and
float.h:158-221); there is no fused multiply-add expression in this SQL.

This proof uses the explicit IEEE754 binary64 nearest/ties-even profile, separate
rounding after every operator, no compiler reassociation, and correctly rounded
finite decimal input conversion. Source strtod makes the platform qualification
relevant; a platform with a nonconforming conversion/rounding environment is not
silently covered. All exact intermediate rationals and nearest-neighbor midpoint
checks are frozen in ieee-arithmetic.json; one prediction addition is exactly a
tie and its even significand is selected. This is bounded primitive authority,
not proof that every possible host build/environment implements the profile.

Default slope25 divided by100 yields exactly.25 in either order, so no coefficient
conversion discriminator exists at that default. The separate ratio pandas .25
interface remains distinct, including full-runner300s startup behavior. To exercise
an order difference, use the admitted non-step override slope5.000001. The renderer
emits5.000001 unchanged, and range[5,100] admits it. Source numeric division has
scale20 and exact output0.05000001000000000000; conversion to float yields lower
coefficient than dividing an already binary64-converted5.000001 by100.

The additive edge-record.md freezes literal input values, source branches and
aggregate outcomes before any candidate/query/runner. It supplies all three
adjacent SAT floats around the comparison, not just a coefficient discrepancy.

## Remaining gates

Numeric-text and operation-order hand-authority gates are now resolved for this
bounded fixed profile. A separate reviewer must check this additive proof/freeze
before using its values in a later materialized wire artifact. Preserve the
original hand draft hashes and the prior reviews unchanged; no expectation rewrite
is authorized. SQL execution, native detector work, full-runner equivalence and
physical adoption require their own task gates. For admitted subsecond times or
larger durations use the full stated scale formula, not the table's16/20 shortcut.
