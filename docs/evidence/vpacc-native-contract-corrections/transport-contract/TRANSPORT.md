# VPACC JSON numeric boundary, adopted before rich hand expectations

Root adopted this contract on2026-12-15 after inspecting existing number-boundary
conventions. It is transport/ABI policy, not new source arithmetic. No evaluator,
native candidate or rich output was executed to choose these outcomes.

Parse valid JSON structure while preserving JSON number tokens until their owning
phase. Do not turn a number into an ordinary string cell or globally reject a
request merely because a later number cannot convert to finite binary64. Rust's
already configured serde_json arbitrary_precision plus float_roundtrip supports
this separation:1e999 is a Number whose as_f64 is None. A default Rust parser
instead rejects the whole line. Python default parsing makes1e999 float infinity;
a preserving number-token/Decimal parse can avoid losing its kind/range before
phase selection. These are parser observations, not recommendations to import
SQL NUMERIC semantics or promote Decimal as a typed measurement.

Fixed-ID/public availability, params, common envelope, structural omission,
conditional role/calibration, frame/identity, clocks and actual row branches keep
their adopted order. Convert numeric tokens only when that phase consumes them.
Never pre-normalize the entire caller object, including ignored cells. Nonfinite
or nonnumeric typed measurements remain missing evidence under existing policy.

| Consuming field/phase | Unrepresentable JSON number |
|---|---|
| coverageFloor | invalid_parameter at /params/coverageFloor |
| numerical commissioned field | invalid_calibration at that calibration field |
| timestamp coordinate | invalid_timestamp at /frame/timestamps/N |
| hardware/role/identity expected string | owning invalid_binding (or configuration kind owner), never number-to-label coercion |
| evaluated numerical measurement or reheat command | missing current numerical evidence; missing_required_input, not arithmetic_unavailable |
| evaluated numeric-zero-one occupancy | unknown occupancy, never truthy/nonzero truth |
| unused column or shortcircuited observation cell | not converted or inspected for numerical eligibility |

A syntactically valid numeric overflow is not a malformed frame merely because
its finite binary64 conversion is unavailable. It does not preempt an unknown ID,
bad parameter, earlier binding error or a structurally omitted channel. Warmup,
unoccupied/unknown occupancy and valid commanded-open reheat branches do not
invent flags for the cells they never inspect. Arithmetic_unavailable applies
only after eligible finite inputs enter the actual adopted arithmetic and a
required intermediate becomes unrepresentable; do not conflate this with an
unavailable input conversion. No CUSUM or summary outcome is specified here.

Finite wire-number underflow rounds to IEEE binary64 normally:1e-999 becomes+0,
-1e-999 becomes-0. Resulting field-domain checks still apply. Thus a positive sigma
that converts tozero is invalid_calibration; a nonnegative slack may be0. Command
branch selection uses its decoded binary64 value, never the sign/magnitude of the
original decimal lexeme. Numeric timestamp tokens use the binary64 coordinate
codec after conversion; exact UTC strings retain their separate exact precision
rules. This does not authorize rounding or truncating ISO submicrosecond digits.

NaN, Infinity and -Infinity identifiers are not JSON numbers and refuse at the
transport syntax boundary, before a private call exists. They are distinct from
valid numeric literals such as1e999. A transport that emits a native-shaped syntax
refusal uses invalid_configuration at the empty root JSON Pointer; it must not
publish success arrays or invent chart/held evidence. Native typed callers never
borrow JSON syntax rules to coerce strings or infer numeric equipment labels.

The preserved first observations include the default-parser divergence and Rust
arbitrary-precision behavior, signed underflow and Python's large-integer overflow.
The first attempt to link an old cached Rust library used an incompatible Homebrew
rustc; it compiled no probe. The successful probes used rustup stable and exact C6
cached serde_json libraries. They parse scalar JSON only, never execute FDD logic.
