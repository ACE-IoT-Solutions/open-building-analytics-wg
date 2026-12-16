# Independent VPACC first-replay verification

CLEAR for the frozen private first replay: Python85/85 and Rust85/85 rich native
outputs match the independent hand expectations exactly. Each capture has76 successes
and9 typed refusals. No candidate or source authority was executed or modified by this
reviewer. This establishes replay/schema/transport agreement, not mathematical source
re-review, native capability admission, commissioned applicability or performance.

The independently authored verify.py checks exact object key sets, ordered arrays,
null/string/Boolean kinds and finite binary64 bits for every numeric leaf, including
signed zero. It uses no tolerance and no candidate/helper arithmetic. Six negative
controls reject bool-as-number, changed signed zero, numeric text, one-ULP drift,
extra fields and array shape drift. Output JSON rejects duplicate keys and non-JSON
NaN/Infinity constants before comparison.

All85 actual outputs from each language, and their full hand expectations, validate
against the actual vpacc-native-result.schema.json with its pinned local references.
The native refusal requires code/path and forbids extra fields. All per-row diagnostics
align with raw/confirmed arrays. Legacy projection permissions do not relax this ABI.
The four schema documents themselves also pass Draft202012 schema validation.
Invalid request fixtures are not prematurely gated through a complete binding schema;
the pinned procedural phase ordering remains the contract authority.

The reviewer read the source-only API/transport/diagnostics and identity/admission/text
overlays. All85 adapter requests were independently reconstructed with csv.reader,
finite full ASCII numeric tokens, retained Boolean kind, exact clocks/equipment labels,
the literal typed-input override and structurally copied supplemental JSON. Every
request, identity/order and rich expected association matches the frozen streams.
No expected output is generated from an actual capture.

All328 pins pass: the input freeze (5da63c0724473c6824263579905a3864eb26ad3a46da72c6ea89b66986056098),
all244 held authority files, both candidate freeze manifests and51 listed candidate
files, fixed candidate commit/clean status, the Rust executable, all18 packet files,
the three clarification manifests/texts, streams and both original NIST PDFs.

Python capture SHA256:da7748860b7a731773085368cdae54e4b5b914a5c157eb29befa008e4564ad57.
Rust capture SHA256:fa145857df6f36e7fa5d3907d31530f7061a9309f476e0ae3c39faf194ca2ba4.
Distinct JSON number spelling explains permissible raw-byte differences; each number's
binary64 value is compared exactly. The first independent verifier run passed without
correction. Raw first log, full per-case outcomes and pin records remain under_generated/.
