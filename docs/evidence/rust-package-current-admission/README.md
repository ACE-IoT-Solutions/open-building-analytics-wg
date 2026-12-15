# Current-base Rust package admission

The independently reviewed F7 package delta is committed as `faa1139c` and composed
with native base `c9a2fb2d` at `952832d8`. All 159 reviewed package/evidence file pins
remain exact. No native kernel, card, schema or public evaluation contract changes.

All seven actual normal producers passed with fresh source digests: Python and Rust
1,769 cases each; PostgreSQL, R and Axon 1,418 each; DuckDB and CDL 1,005 each. The
rebuilt 81-definition matrix has 227 verified cells. The first quality check correctly
reported stale generated review badges after the provenance change; fresh producers,
matrix and review artifacts were regenerated, then `make lint cards` passed.

R 4.6.2 was installed and run in an owned, capped offline container. Its installed
source manifest is byte-identical to the prior full current-version package proof.
The prior current/previous package checks remain scoped historical evidence; they
were not rerun. The unchanged Axon library/image was reused only after checking
maintained package files, all 81 card bytes, generated bindings and artifact witnesses,
then running the actual normal producer.

The committed core also passed ordinary `cargo package --locked` without
`--allow-dirty`. Its new archive again passed 17 extracted unit tests on Rust 1.85,
all 1,769 independent cases, strict 81-card comparison and typed/tamper controls.
The full-output hash stayed equal to the earlier frozen artifact's output. Original
archive and comparator-correction evidence remain unchanged in their own directories.

The rebuilt frontend passed types, 33 Node tests, lint, formatting and production
build. In an exclusive quiet window the unchanged full 147 browser tests passed in
3.6 minutes, followed by the mounted-base test in 1.1 seconds. Original worker,
chart and capacity thresholds/cohorts were retained; raw samples were copied outside
cleanup before the mounted check. Only the owned preview port/config paths changed.

This browser run is explicitly the pre-cache native transport snapshot. Native PR40's
separate APAR worker-cache follow-up is pending integration and targeted verification;
these local results do not replace its exact-head Linux performance gate. Registry
publication, merge approval and a whole-workplan completion claim remain outside this receipt.
