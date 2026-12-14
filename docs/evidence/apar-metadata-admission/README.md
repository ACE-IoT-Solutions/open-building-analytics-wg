# APAR metadata0.4 admission on native Source0.3

This isolated admission starts at 89d6011aa19553ca8f46ae1aef8a6020a26c7456,
which already admits the pinned Source profile in Python, Rust, SQL/PostgreSQL,
R and Axon. The APAR source/schema/card layer and separately reviewed schema/S5
fixes are applied without copying the older generated preview.

There are59 definitions and1769 literal cases: the original31/1418 plus28/351
APAR definitions/cases. APAR cards remain draft and every native capability is
absent. Numerical support remains canonical0.2 and Source0.3; metadata0.4 and
readable-card versions are declared separately. No numerical algorithm or profile
was added or changed. The original confirmed R maintainer fields are preserved.

The original31 cards,4318 vector files,213 other rule files and immutable Source
profile registry remain byte-exact against89d6011. All complete Axon function
bytes remain exact. Only its stale library metadata description is corrected;
the current tree's Xeto artifact was actually rebuilt and checked against source.

## Actual local verification

The focused metadata/schema suite passes536 tests. `make cards` and `make lint`
pass, including source pins, original role witnesses, review artifacts, types,
500-line and relative-link checks. The 59-card metadata reader output is
regenerated, not inferred from a stale preview. Vue/generated Rust/card types,
domain-boundary checks and31 Node tests pass. Compiled WASM executes1418 immutable
cases, deeply describes all59 cards and refuses all28 APAR definitions. Its Node
smoke timings were measured with other producers running and are not browser or
fixed-cohort performance acceptance.

Seven ACTUAL normal producer reports are refreshed: Python/Rust/PostgreSQL/R/Axon
have1418 cases each; DuckDB/CDL have1005 canonical cases each. The resulting59-row
matrix has171 verified cells,168 not-implemented APAR cells and15 inexpressible
Source/CDL cells. No APAR row is promoted by successful existing kernels.

R's installed current/previous wrappers are retained in separate receipts. Their
catalog tests now distinguish59 packaged definitions from31 native identifiers,
verify all28 APAR descriptors and exercise typed refusal before malformed input.
This changes no R numerical function or Source0.3 contract.

## Infrastructure finding and limits

An initial Axon image build failed before runtime because its broad repository
build context raced an unrelated transient Cargo rmeta file. The failed125 log is
retained. No guard or source was bypassed: identical four runtime image inputs and
the actual local pinned image ID were checked, then only that image was reused.
The new metadata library was freshly compiled and its actual1418 report passed.
Root tracks build-context isolation as a separate change.

No production browser suite, deployment, native APAR execution, new lesson or C4
completion is claimed. No report uses fabricated APAR outputs. The original
independent freezes/peer receipts remain historical; local admission changes are
recorded separately. Shared primary and sibling trees were untouched, and this
branch is not pushed or deployed.
