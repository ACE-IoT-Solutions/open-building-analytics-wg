# Additive PostgreSQL17.12 execution-error source contract

This source-only correction preserves all prior packets/freezes. Admitted finite
history values do not guarantee successful RESET arithmetic. If a reached source
float operation raises numeric-value-out-of-range, the complete request fails:
{"error":{"code":"source_execution_error","path":"/history","sqlstate":"22003"}}
The error has exactly these three fields. There is no partial timeline or summary,
no equipment attribution, NaN/infinity replacement, fault comparison or coercion
into an admission error. Existing semantic admission and its error order are unchanged.

## Exact pinned arithmetic authority

PG commit702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85. Existing packet pg/float.h:158-168
and182-192 check float8 add/sub result infinity with neither operand infinite,
then call float_overflow_error. Lines208-219 do the same for multiplication and
also call float_underflow_error when result==0 and both operands!=0. A nonzero
subnormal multiplication result is accepted. The comment at136-144 excludes an
addition/subtraction underflow check. pg/float.c:79-92 raises ERROR with
ERRCODE_NUMERIC_VALUE_OUT_OF_RANGE for either case. New pinned
src/backend/utils/errcodes.txt:191 maps that macro exactly toSQLSTATE22003.
float.c:763-790 wraps these checked operations. Source float8abs at650-655 does
not convert a previously raised arithmetic error into a comparison result.

RESET SQL:37 separately computes (OAT-reference), coefficient*delta, SATreference+
product, SAT-prediction, abs, strict comparison. Keep numeric percent division and
numeric→binary64 conversion from the existing authority. Apply checked PG float
semantics at every reached double operation. Do not use host infinity/NaN comparison
as the source result. TRIM's source predicate performs comparisons, not this RESET
arithmetic chain. For bounded admitted RESET controls the multiplication coefficient
is positive and <=1 and a nonzero OAT delta near reference[10,26.666667] is separated
by at least2^-49; hence multiplication underflow-to-zero is unreachable. Nonetheless
the float primitive's source underflow rule remains authoritative. Do not manufacture
an admitted underflow case by overriding reference outside its range.

## Source expression evaluation boundaries

New pinned executor execExpr.c:1780-1859 builds CASE arms in order, evaluating a
WHEN condition, jumping over its THEN on false/null and jumping to end after a
selected THEN. The residual belongs to RESET's fourth WHEN condition, after three
safe inhibit conditions (SQL:34-37). Native must not hoist/eagerly evaluate it before
those earlier arms. Missing proof, stopped/unknown fan or NULL required measurements
can suppress the arithmetic exactly as those explicit CASE arms prescribe.

execExpr.c:2143-2186 builds COALESCE arguments with JUMP_IF_NOT_NULL; subsequent
arguments are not evaluated after the first non-NULL. RESET's COALESCE calls here
contain simple data/constants; this is not permission to evaluate later expressions
eagerly. Full branch semantics include SQL three-valued Boolean values; WHEN selects
only true, not unknown. New doc/src/sgml/func.sgml:19700-19710,19787-19806 and
19843-19851 pins the conditional-expression rules and planning caveat.

SQL AND/OR operand order is not generally a guaranteed left-to-right language rule.
New syntax.sgml:2512-2543 permits reordering/omission; do not infer a protection
boundary solely from text order inside a Boolean expression. The first raw guard's
AND and third guard's OR contain only safe comparisons/NULL tests. The dangerous
arithmetic is protected by distinct row CASE arms, not Boolean operand ordering.
Pure constant subexpressions can be planned early (syntax.sgml:2563-2588); admitted
parameter-only percent division is safe. Hazardous RESET residual operands are row
Vars, so the whole expression cannot be evaluated as a planning-time constant.

An outer CASE does not generally suppress aggregates: syntax.sgml:2591-2612 says
aggregates are computed before other SELECT/HAVING expressions. Do not assume the
final global-skip CASE prevents evaluation of aggregate arguments or upstream row
arithmetic. For this actual RESET global skip, a separate proof suffices: enabled
all-NULL operating status makes first row raw arm true via COALESCE(NULL,0)<=.05;
whole absence of both fan fields makes fan_on NULL and second arm true via
COALESCE(NULL,0)=0, even with proof disabled. Those row guards prevent risky arithmetic
for every skipped row. Keep full source SQL as authority, including all trace work;
no general partition-skip optimization or error-suppression policy is introduced.

## Packet selection and review gate

This is source authority only. No private controls, expected results, arithmetic
example tables, verifiers or candidate outputs are supplied to writers. New source
witnesses are preserved originals with hashes/Git blob identities in pg-source-pins.json;
their size is allowlisted as preserved upstream authority, not authored modules.
All original source and schema packets remain immutable. Independently authored
private additive controls remain frozen separately pending independent review;
no materialization, source query or candidate replay establishes this correction.
