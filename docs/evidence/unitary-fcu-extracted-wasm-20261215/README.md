# Extracted FCU WASM transport behind unavailable source cards

The real binding is packaged, checked against all 17 authored package members,
extracted and built with pinned wasm-pack 0.15.1 and exact Rust 1.85. Its dependency
patch points exclusively to the previously verified extracted core, supplying
separate positive, actual-NIM and malformed-card metadata variants. No checkout
core is used. All original global FCU cards remain unavailable.

The first positive binding execution passes all 272 declared scoped cases: 47
complete independent hand envelopes, 107 source-scoped truth/status/duration
comparisons and 118 transport controls. All three variants check unknown-family
selection; the actual-NIM binding checks five unavailable cards and the separate
negative variant checks the malformed card. Proxy payload getters are never
called. Seven non-string positive payloads refuse shape and two generic typed
API calls refuse batch-only before touching their poison arguments.

Original JSON request strings enter the strict native parser unchanged. Only
returned native JSON is parsed for comparison or presentation. Complete raw
response serialization is retained, including signed zero. All response fields
and scalar kinds are compared under each explicit scope. The 13 strict full
legacy conflicts remain separate and are not passes.

Complete offline baseline/final dependency name, version, source and checksum
inventories have zero additions or changes. Raw locks and diffs remain alongside
compiled JS/WASM artifacts, literal input cases, raw native responses and logs
in the archive. This gate does not claim worker/UI correctness, performance,
global capability admission or current seven-language conformance.
