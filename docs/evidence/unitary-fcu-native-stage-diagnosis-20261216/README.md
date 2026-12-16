# Actual shipping FCU native stage diagnosis

Actual shipping WASM 5fc27484137119f62c30b08c51d0b9dd3c34edc0398bcd9535336bd70f0063da is byte-identical to the frozen positive asset. Only a separate JavaScript worker copy gains timers. Complete final responses for all five rules still match reviewed 2,000-row hand expectations. No scientific implementation, payload, guard or acceptance test changes.

| Rule | Native API median ms | JSON parse | Both 200-record projections | Whole worker | Roundtrip |
|---|---:|---:|---:|---:|---:|
| FC1 | 21.3 | 0.4 | 0.1 | 21.8 | 22.2 |
| FC2 | 23.9 | 0.5 | 0.1 | 24.7 | 25.0 |
| FC3 | 23.8 | 0.5 | 0.1 | 24.6 | 24.8 |
| FC4 | 29.4 | 0.6 | 0.1 | 30.2 | 30.7 |
| FC5 | 28.6 | 0.6 | 0.1 | 29.3 | 29.8 |

Five warmups and all 25 diagnostic samples are retained. Native API includes bridging, validation, evaluation, result construction and serialization, not a pure kernel timer. It dominates roughly 95% of worker time. These are diagnosis, not acceptance measurements.

A V8 profile samples 100 ACTUAL shipping FC4 calls, producing 93,308,400 output characters. Shipping has no name section. Rebuilding the exact extracted positive crate with Rust1.85 and the same dependencies, then wasm-bindgen0.2.130 --keep-debug and wasm-opt130 -O -g, yields names with ALL TEN noncustom sections, including code and data, byte-identical to shipping. Only that proven map names the ORIGINAL shipping profile. No changed debug-build offsets or source-line attribution are used. Earlier failed feature/variant/workspace/module-format setup attempts remain recorded and supply no positive attribution.

Of 19,323 samples, json::schema ancestry contains 9,148 (47.34%); Parser::value 5.44%; Number::from_f64 1.58%; ryu::format64 2.93%. Inclusive counts overlap and must not be added. Dominant memcpy/formatting stacks occur under recursive json::schema. Inspection finds a matching loop-invariant allocation: the numeric-kind guard formats the same binding pointer inside the any predicate for every numeric token across the complete request. This is the strongest localized first target, ahead of the initial float-format hypothesis. No optimization is part of this evidence.

The archive retains exact instrumentation, raw stage samples, actual CPU profile, function map, complete section identities, name-bearing artifacts, replay failures and stack ancestry. UI teardown is not independently isolated; the native bottleneck already prevents 5 ms worker conformance.
