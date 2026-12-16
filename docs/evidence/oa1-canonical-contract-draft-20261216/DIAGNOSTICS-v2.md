# Private draft diagnostic amendment v2: explicit JSON resource domain

The original DIAGNOSTICS.md v1 remains immutable historical contract. This
amendment deliberately narrows that private v1 domain: at most96 simultaneously
open JSON object/array containers, counting a root object as1. The limit applies
in strict JSON admission before semantic shape, including discarded legacy alias
values. It is below default serde's128-container recursion budget and is proposed
as the shared Python/Rust boundary; no public transport is changed.

Admission/selector still precede touching payload. Decode UTF-8 strictly, then
scan original JSON text for open containers outside quoted strings and escapes.
Exceeding96 returns strict_json at empty path before semantic checks. The JSON
decoder continues to validate syntax, strings and decoded duplicate keys. Braces
and brackets inside strings, including escaped quotes/backslashes/Unicode escapes,
are not containers. Invalid nesting/syntax remains strict_json, not repaired.

Finite numeric admission is semantic, not a global token policy: ordinary JSON
lexeme1e400 in a discarded legacy alias must remain ignored when a valid new key
wins. Its nonfinite binary64 projection is never used by arithmetic. Named
NaN/Infinity constants always refuse strict_json even in discarded data. Surviving
nonfinite numeric cells/parameters refuse their existing typed semantic code.
No corpus goldens or original source outputs are altered by this amendment.

Predeclared depth95/96 ignored-alias requests are accepted and retain the pinned
healthy aggregate; depth97 refuses strict_json. Additional literal braces/escapes,
ordinary huge numeric alias and named nonstandard-number controls are frozen
before any decoder change. Full scientific expected fields remain copied only
from the original healthy source oracle, not a candidate evaluation.
