# OA-1 PostgreSQL operation/type/scale review

This is source-only preparation, not a decimal-portability claim or a replay of
the original detector. Eight bounded primitive expectations are hand-declared
before querying the engine. No candidate codec generates their expected values.

OA SQL source79–135 uses timestamp subtraction then EXTRACT(EPOCH), whose result
is NUMERIC. Exact PostgreSQL microsecond intervals yield scale6; rejected holds
use literal0.0 (scale1). CASE resolves both to unconstrained NUMERIC but does not
homogenize their per-value display scale. Window/final SUM keeps the maximum
input scale. Fault/covered/active hours divide the selected NUMERIC SUM by
literal3600.0. Global skip directly returns0.0 for covered/active (scale1), while
fault is NULL. Empty input has no group. Percentage is left-associated
100.0*confirmedHeld/NULLIF(activeHeld,0.0), then COALESCE(...,0.0); it is not a
ratio of rounded hours. Its fallback zero can have a different scale.

Sensor columns are DOUBLE PRECISION, so temperature subtractions/ratio/ABS and
threshold comparisons follow their selected float8 operator routes. They are
separate from exact elapsed NUMERIC operations. Confirmation compares NUMERIC
streak totals with the original rendered numeric/integer literal, after the
source renderer's float multiplication by60 and formatting. A confirmation
seconds adapter must preserve that literal route, not assume real-number inverse
conversion seconds→minutes→seconds is bit-identical.

Source platform witness is PostgreSQL REL_17_12, commit
702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85, already pinned in
`docs/evidence/openfdd-profile-proposal/pg-source-pins.json` and the retained
reset source packet. timestamp.c interval extraction uses microsecond coefficient
and scale6. numeric.c select_div_scale9831–9893 uses base10000 quotient weight,
minimum16 significant digits and both input scales; division rounds at the
selected scale. For300/3600 quotient weight−1 selects20; for2µs/3600 weight−3
selects28; for30000/600 weight0 selects16. The fractional expected texts are
hand-rounded1/12 and1/1800000000 at these scales. SUM300.000000+0.0 has scale6.

[PostgreSQL17 date/time reference](https://www.postgresql.org/docs/17/functions-datetime.html)
identifies EXTRACT's numeric return; the
[numeric reference](https://www.postgresql.org/docs/17/datatype-numeric.html)
distinguishes unconstrained NUMERIC from fixed-scale coercion. These general
references do not establish OA native output equivalence.

The original74 detector outputs were checked at rational tolerances, not exact
decimal-byte parity. These eight primitive controls are bounded type/scale
witnesses only. Full OA operation coverage, conditional scale branches,
float8-overflow/refusal priority and portable raw output remain unproved.

The first eight primitive SELECT controls passed complete type, scale and text
comparison on PostgreSQL17.12. Raw first stdout/stderr and receipt are retained.
Frozen expressions/expectations were unchanged. This is additional primitive
evidence, not full OA decimal portability or an original-detector rerun.
