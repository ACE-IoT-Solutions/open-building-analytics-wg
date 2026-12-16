# Exact FCU JavaScript string ingress

The original 4525ceae binding passed its 272-case source corpus but had a separate
direct bridge edge defect: wasm-bindgen repaired literal unpaired JavaScript
UTF-16 before the strict native parser. The worker guard did not protect direct
public calls. Both original bridge-gap reproductions and original corpus evidence
are retained; neither is relabeled as general string fidelity.

The public binding now completes capability/card preflight first, then checks
primitive string well-formedness in one native JavaScript call before as_string.
The standard built-in is used when available, with a native JavaScript code-unit
loop fallback. There is no per-character FFI, new dependency, numeric conversion,
input JSON parse/redump, core equation or card change. Invalid literal UTF-16 uses
the native strict-syntax refusal with request_shape and empty path.

A new package/extraction builds the same 17 authored binding members against the
exact positive, actual-NIM and malformed-card extracted cores. The positive
binding passes all 272 declared scoped cases; existing Proxy, wrong-kind, unknown,
card and generic guards pass. Thirty-six supplementary direct bridge checks cover
literal high/low surrogates, ASCII-escaped invalid Unicode, valid pairs and valid
multibyte strings in both built-in and fallback modes. Valid text produces the
unchanged complete native response; actual-NIM preflight still wins first.

The first rebuild asserted these edge outcomes but its consumer did not yet emit
the edge field. That evidence-field-only omission was corrected, then the targeted
edge supplement recorded all outcomes without rerunning the unchanged 272 corpus.
Exact Rust 1.85 no-deps strict clippy and Python tooling types pass. All resolved
dependency versions, sources and checksums remain unchanged.

The archive contains the real three browser packages, including required inline
JavaScript snippet files. Frontend packages must be copied recursively. Original
source cards remain unavailable. This does not establish performance or final
worker/UI admission; the 13 strict full legacy conflicts remain separate.
