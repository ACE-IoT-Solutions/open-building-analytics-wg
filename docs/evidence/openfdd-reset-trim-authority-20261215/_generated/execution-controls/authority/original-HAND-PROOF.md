# Private additive original hand proof, awaiting independent review

No source query, candidate replay, runtime detector or native numeric kernel ran.
The literal controls were authored before this prose and frozen separately. Do not
materialize these records before independent review. Two identical literal rows
at00:00 and00:15 imply held[900,0], confirmation0, elapsed[900,900] for unchanged
raw states. Existing independently proved duration text rows supply the copied
quarter-hour summary strings; no new numeric display scales are inferred.

Let M=(2-2^-52)*2^1023, the exact largest finite binary64. Its decimal shortest
roundtrip identity is1.7976931348623157e308. M/2 has decimal identity
8.988465674311579e307. The ULP at these magnitudes dwarfs20 and12. With coefficient1,
subtracting reference20 from either ±M (or ±M/2) rounds back to that value; multiplying
by1 preserves it; adding12 rounds back to it. Outer MAX-(-MAX) or -MAX-MAX has exact
magnitude2M beyond finite range, triggering float8_mi overflow ERROR, not an infinite
residual comparison. Half-magnitude opposing values instead subtract to exactly±M,
finite. SAT0 versus predictionM gives-M, finite. These prove the two error controls
and two nearby finite controls without executing binary64 arithmetic.

For subnormal-residual, OAT8-reference20=-12, coefficient1 yields-12, referenceSAT12
adds to exactly0. SAT5e-324 denotes minimum positive subnormal2^-1074. Subtraction
from zero preserves that subnormal. float8_mi has no zero-underflow check; abs preserves
it and comparison with error1 is false. This is an admitted finite/subnormal no-error
control. It is not a multiplication-underflow case.

## Why admitted RESET multiplication cannot underflow

The admitted reference OAT belongs to[10,26.666667]. Conversion of its rendered
shortest-roundtrip numeric literal to binary64 recovers a value in that interval.
Any distinct binary64 OAT differs from such a reference by at least2^-49, the
smallest local representable spacing in the interval's binades. Rounding that
subtraction cannot yield a smaller nonzero magnitude. A coefficient from admitted
slope[5,100] divided as NUMERIC by100.0 is between.05 and1, and its rounded binary64
value is safely greater than1/32. A nonzero exact product therefore has magnitude
at least2^-54, hundreds of orders above minimum normal2^-1022. Its rounded result
cannot be zero or subnormal. Exact zero delta is legal and never triggers the
float8_mul nonzero-operands underflow condition. A MIN_SUBNORMAL intake input does
not make delta tiny: it is subtracted from a reference at least10.

The minimum reference bound rules out constructing delta MIN_SUBNORMAL by setting
reference0. Therefore no admitted RESET underflow-to-zero control exists. The
separate primitive-only witnesses do not claim valid profile requests. For their
coefficient c=3602879701896397/72057594037927936 (binary64 nearest.05), 0<c<1/2.
Multiplying minimum subnormal by c is below half a minimum-subnormal quantum,
rounding to zero with both operands nonzero: PG raises underflow22003. For delta
2^-1070=16 minimum-subnormal quanta, .5<16c<1.5, so product rounds to one minimum
subnormal, nonzero and accepted by float8_mul. A zero delta is accepted as zero.
These are pure primitive arithmetic identities outside admitted RESET delta reach.

## Exact branch controls

Enabled proof with operating0 selects first raw CASE arm, so unsafe arithmetic is
not reached; known0 contributes covered but not active. Disabling proof instead
makes that arm false, so with fan1/measurements present the overflow is reached.
Fan status0 overrides command1; second raw CASE arm returns0, preserving active
seconds because fan evidence exists. SAT NULL or OAT NULL selects third arm before
any residual evaluation. All operating NULL plus enabled proof selects first arm
for every row by COALESCE(NULL,0)<=.05, and creates global proof skip. All fan inputs
NULL with proof disabled selects second arm by COALESCE(fan_on,0)=0 and creates
global fan skip. These omissions follow row CASE arms, not assumed laziness of the
outer SELECT CASE around aggregates. Both skip controls still have literal timeline
holds and false raw; source summary is null,0.0,0.0,null.
