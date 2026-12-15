# Final composed RESET/TRIM first acceptance

Composed source merges Root e120d6ea with the previously reviewed transport and UI fixes.
All seven conformance reports match the current source. Rust passes 2,880 cases; production
portal build and six functional browser checks pass. Existing core/CLI archives match284/17
current source members. The new WASM shipping archive builds against the extracted source-matching
core; all270 cases and UTF8/ownership guards pass on the actual extracted binding.

The single original quiet performance cohort fails: RESET worker p95 5.8ms exceeds5ms,
and full200-row UI p95 27.7ms exceeds16.7ms. The100k capacity test passes. All original
warmups, samples, budgets, fields and test bytes remain unchanged. No retry was performed.
Source and actual executable asset hashes remain unchanged across the run. Performance
acceptance is OPEN; successful functional/conformance checks do not close that gate.

The complete lossless proof archive includes every first timing sample and log, source/asset
freeze, extracted package/source/build and transport controls, and the initial wrong-preview-cwd
functional harness failure. That harness was corrected by serving the identical frozen build
from web/dist; all six functional tests then passed. No native source was changed.
