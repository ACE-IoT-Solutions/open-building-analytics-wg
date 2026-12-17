# Portable VPACC lexical transport

This explicit OBA transport amendment changes no channel equations, calibration,
occupancy, clocks, warmup, held intervals or diagnostics. R remains unavailable
until its implementation and installed artifacts qualify.

## Lexical domain and resource boundary

Requests are UTF-8 JSON without a byte-order mark. Decoded strings and keys
contain Unicode scalar values. Escaped NUL retains its identity, distinct from
an empty string, null and literal backslash-u text. Valid surrogate pairs and
their literal UTF-8 encoding compare identically. Unpaired surrogates, malformed
UTF-8 and unescaped JSON controls refuse at lexical ingress with the root
`invalid_configuration` envelope, including ignored values and values later
overwritten by a duplicate key. Replacement and truncation are forbidden.
Codepoints are never normalized or trimmed for identity comparison.

The maximum is **127 nested object/array containers**, including the root.
An empty object or array counts as one; a scalar adds zero. Every path obeys
the bound, including ignored root members. Thus 127 nested arrays with either
a scalar or an empty innermost array are decodable; 128 containers refuse.
This resource policy matches the adopted Rust 1.85 transport's existing budget.
It is not a JSON grammar requirement or an R host limitation. Python's earlier
acceptance above this range and R's inconsistent scalar/empty limits need repair.

Ordinary objects remain objects. Numbers retain their tokens until their owning
numerical phase; ignored huge numbers are never eagerly converted. After escape
decoding, the last duplicate key wins, including NUL-bearing keys. Null presence
and array order are retained. Unknown-key priority compares decoded codepoints.
JSON Pointer escapes tilde and slash while preserving NUL, which the output
encoder escapes. Host limitations cannot change a valid string's owning phase.

Each route keeps its existing availability and selector precedence. Lexical
checks apply when that route reaches raw decoding. Typed mapping/frame APIs
retain lazy owned-field validation, without recursive Unicode/depth scans or
eager numeric conversion.

## Nonblank metadata and R text carriers

Nonblank metadata uses Unicode 15.1 `White_Space`: U+0009–000D, U+0020, U+0085,
U+00A0, U+1680, U+2000–200A, U+2028, U+2029, U+202F, U+205F and U+3000.
Python's additional U+001C–001F are not whitespace here. This only decides
blankness; stored identity and provenance remain exact.

R transport accepts an unclassed raw UTF-8 byte vector, an ordinary scalar
character or a scalar character with exactly the `json` class representation
used by jsonlite. This specifies
structure, not constructor provenance. Unwrapping cannot dispatch user methods.
Typed metadata/numeric cells gain no lexical types from a class label.
R raw ingress is UTF-8. Marked non-UTF-8 host text must be rejected rather than
decoded using a guessed locale; caller conversion belongs outside this API.
ASCII and validated UTF-8 host text retain exact codepoints. Emitted numbers
use ASCII JSON grammar and retain binary64 values including negative zero,
without mutating caller locale/options. Dot-locale tests alone cannot establish
behavior under an unavailable comma locale.

## Source basis and verification limits

[RFC 8259 sections 7–9](https://www.rfc-editor.org/rfc/rfc8259.html#section-7)
describe escapes, Unicode interoperability and permitted parser resource limits.
The scalar restriction and exact 127-container limit above are OBA choices.
The [Unicode 15.1 property file](https://www.unicode.org/Public/15.1.0/ucd/PropList.txt)
has SHA-256 `05672956317b6296bc2ec3d6cef1f6452b57ff4f2efc6dc55b0a19277d5fcfd1`
and declares the 25 whitespace codepoints above. Rust's existing budget is in
`packages/rust/crates/oba-rules/src/json_transport.rs` at `b35ce44f`.
Parser controls establish their declared boundaries, not scientific conformance,
R capability admission or arbitrary-input parity.
