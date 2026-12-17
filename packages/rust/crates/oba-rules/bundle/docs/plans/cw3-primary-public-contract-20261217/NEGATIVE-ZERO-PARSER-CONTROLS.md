# CW parser first-failure repair controls

First source46e57277: complete scientific21, conversion45 and default unavailable
controls passed; strict wire test failed on literal-0. Actual bits were+0. The
original test already required-0 and-1e-400, before the first call. Used binary,
all66 actual bodies and first logs remain immutable in
/tmp/oba-cw3-rust-public-source-first-20261217. No expected body was changed.

The narrow proposed CW-only correction uses the existing raw structural visitor
to construct ordinary Value::Object/Array, retaining decoded-key uniqueness.
Scalar token EXACTLY-0 becomes a negative-zero Number. Other scalar decoding stays
serde_json1.0.145 with pinned arbitrary_precision/float_roundtrip. No shared
json_transport code, original byte slice, quantity, rule arithmetic or threshold
changes. Normal valid paired Unicode decoding and strict depth96 remain unchanged.

Predeclare additional explicit controls BEFORE corrected calls:

| Raw scalar/container | Expected |
|---|---|
| -0, -0.0, -0e0, -1e-400 | numeric; finite binary64 bits8000000000000000 |
| 0, 0.0 | numeric; bits0000000000000000 |
| 1, 1.0 | numeric; bits3ff0000000000000 |
| 9007199254740993 | numeric; correctly rounded f64=2^53, bits4340000000000000 |
| 1e400, -1e400 | JSON NUMBER kind remains; finite cell admission refuses columns, not strict_json |
| {"x":-0,"y":[-0,1e400]} | all numeric positions retain the corresponding kinds/bits; raw input bytes unchanged |
| {"$serde_json::private::Number":"1"} | ordinary object; numeric admission refuses columns |

Existing original strict controls (escaped/nested duplicate keys, malformed UTF8,
unpaired/paired surrogate decoding, quoted braces, depth95/96/97) remain mandatory.
No original-source oracle, generator or scientific dataset replay is authorized by
this repair. Source review precedes corrected test execution.
