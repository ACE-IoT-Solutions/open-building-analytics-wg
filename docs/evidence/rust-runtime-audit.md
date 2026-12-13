# Final M1 Rust input and performance audit

2026-12-13. The batch/streaming API and all 71 independent vectors remain unchanged except that
malformed batch column shapes now reject consistently with Python and SQL.

## Input-shape correction

Previously the Rust columnar evaluator checked lengths only for columns that existed. Omitting a
required column could silently become unknown, or equipment-off could hide the malformed shape.
The batch path now checks every card-required role column before folding observations. A present
column containing null/NaN values still represents unknown evidence. `State::step(Sample)` keeps
missing scalar observations unknown. Two regression cases distinguish absent batch column,
null cells and missing streaming scalar. The package README records this public API contract.

## Measured hot-path correction

The previous window history cloned the entire owned Sample, including its BTreeMap and role-name
Strings, for every complete observation. Current predicates require one historical scalar each:
duct pressure, operating state, or normalized sensor value. History now stores a private Copy
observation containing only timestamp and scalar value. The complete previous Sample is retained
for exact held-input timer events; no timer, missing-data, predicate or duration semantics changed.
Old window retention was already bounded by elapsed window width, so this correction is not
presented as fixing an O(n²) history bug. It removes per-observation map/string allocations and
window-time map lookups. Returned output/timeline arrays still grow with the series length.

The prior serial browser gate was borderline at p95 exactly 5 ms and correctly failed a strict <5 ms
budget. After the real allocation correction, one independent Node compiled-WASM run measured
1.566 ms median /1.950 ms p95 over 25 runs of 2,000 samples. The separate final actual browser suite
reported 10/10 passing, with 1.80 ms median /2.20 ms p95 for its warm worker; the browser gate was
not relaxed. Browser result ownership and final receipts are in the coordinating/foundation audit.

Native workspace tests pass 11 cases, including sparse timer events, weighted-window arithmetic,
transition-window boundaries, missing evidence and input-shape regression. All 71 golden cases
pass in native batch and streaming folds and actual compiled WASM. Clippy denies warnings; Rust
1.85 compatibility and generated TypeScript checks pass. Current result reports bind the exact
maintained Rust source plus the shared frozen spec/card/vector corpus.
