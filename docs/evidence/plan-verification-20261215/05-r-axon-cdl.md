# Verification ledger: r axon cdl

Audit base: `0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`, 2026-12-15. [Scope and priorities](README.md).
Original requirements: [05-r-axon-cdl.md](../../plans/05-r-axon-cdl.md). Original checkboxes are unchanged.

Package states apply only to the explicit scope below. A verified native slice does not complete later families.

| Package | State | Concrete evidence | Scope / remaining work |
|---|---|---|---|
| R0 | verified | [Evidence](../r/r2/native-r2.md) | Native data.table stages/API/drift, confirmed maintainer and current/previous R checks accepted. |
| R1 | verified | [Evidence](../r/native-m1.md) | Slice Level 2 runner accepted. |
| R2 | verified | [Evidence](../r/r2/peer-review.md) | 15 AHU kernels/operating-state stages and exact parity accepted. |
| R3 | partial | [Evidence](../r-source-admission/admission.md) | 15 Source profiles admitted; remaining Open-FDD/APAR/VPACC/AIRCx, LBNL vignette and r-universe installation/publication remain. |
| AX0 | verified | [Evidence](../axon/integration.md) | Pinned Haxall container/image and real headless compiled-library harness accepted. |
| AX1 | verified | [Evidence](../axon-native.md) | Xeto lib, handwritten core and generated metadata drift evidence accepted. |
| AX2 | verified | [Evidence](../axon/live-acceptance.md) | Canonical slice/all 15 AHU and executable Haxall use guide accepted. |
| AX3 | verified | [Evidence](../axon-fantom-current/acceptance.json) | Actual pod packaging/binding/workflow and annual profiles accepted; no numerical Fantom kernel selected by benchmark. |
| AX4 | pending | [Evidence](../owner-decisions.md) | Second runtime harness/separate reports/equality or differences absent; external issue/vector offers and public runtime naming held. |
| AX5 | partial | [Evidence](../axon-source-admission.md) | 15 Source profiles admitted; remaining Open-FDD/APAR/VPACC/AIRCx native bodies and same-vector Haxall checks pending. |
| CDL0 | partial | [Evidence](../cdl-prior-art.md) | Prior-art/Buildings file-content review, convention and published crates accepted; contact held, later-family reuse/expressibility decisions pending. |
| CDL1 | verified | [Evidence](../cdl-admission.md) | Hand-built slice standard-block graphs validate and execute; preserved independent originals. |
| CDL2 | verified | [Evidence](../cdl-editor-layout/public/host-production/acceptance.md) | 16 canonical typed generators, hand-graph equivalence and actual editor layout accepted. |
| CDL3 | verified | [Evidence](../cdl/root-integration.md) | 1005 canonical cases execute in real cdl-exec with exact traces and bounded refusals. |
| CDL4 | verified | [Evidence](../cdl-final-compatibility/linux/acceptance.md) | 16 actual Linux Modelica/CXF structural roundtrips accepted with explicit final-qualifier compatibility layer; no numerical Modelica simulation claimed. |
| CDL5 | pending | [Evidence](../../../conformance/matrix.md) | No wider family graph verified:28 APAR native cells pending and43 explicit not-expressible cells. Audit each expressible family, implement or document exact reason without approximation; keep public list current. |

## Individual feature ledger

Feature IDs count the original plan checkboxes in source order within each package. Read each alongside its package evidence and remaining scope. `partial` means the feature has unfinished scope; it does not assert that all its artifacts are absent. `verified` remains limited to the recorded corpus/revision and explicit acceptance, never future breadth.

| Feature | State | Original requirement |
|---|---|---|
| R0.1 | verified | Standard package layout (`DESCRIPTION`, `NAMESPACE` via roxygen2, `R/`, `tests/testthat/`, `inst/cards/`). testthat 3rd edition. Lint with `lintr`, format with `styler` or `air`. |
| R0.2 | verified | Decide the data idiom and record it in `packages/r/README.md`. Recommendation: `data.table` for the core (`rleid` for streaks, `frollmean` for windows, `shift` for lags), because elapsed-time confirmation is a run-length problem; accept data frames and tibbles at the public boundary and return a data frame. Use `slider::slide_index_*` only where a true time-indexed window is needed. |
| R0.3 | verified | `R/core-*.R` mirroring the stage names in `spec/semantics.md`. |
| R0.4 | verified | Public API: `oba_run(rule_id, data, params = list())`, `oba_rules()`, `oba_describe(rule_id)`. Timestamps are `POSIXct` in UTC. |
| R0.5 | verified | Card data copied into `inst/cards/` at build time with a drift check. |
| R0.6 | verified | CI job: `R CMD check` with no warnings on the current release and the previous one. |
| R1.1 | verified | `R/rule-g36-mzvav-fc01.R`, `fc04`, and the flatline rule. |
| R1.2 | verified | `Rscript packages/r/conformance/run.R --rules <glob> --out results.json`. |
| R2.1 | verified | FC1–FC15 and operating-state determination. |
| R3.1 | partial | Open-FDD family, APAR, VPACC, AIRCx. |
| R3.2 | partial | A vignette that walks one rule end to end with the LBNL extract and base or ggplot2 graphics. |
| R3.3 | partial | Publish through r-universe; treat CRAN submission as a later owner decision. |
| AX0.1 | verified | `packages/axon/container/Containerfile`: Haxall at a pinned release on a pinned Java base, built with Podman. Record the image digest. Cache it in CI. |
| AX0.2 | verified | Harness `packages/axon/harness/`: load a vector as a grid (Zinc or CSV), evaluate the rule function through `axonsh` (or the Haxall evaluation API from a small Fantom script), read the result grid, write conformance results. Decide between scripted `axonsh` and Fantom `HxTest` classes after a spike; record the choice. |
| AX0.3 | verified | Define the data shape in `packages/axon/README.md`: input is a history grid with a `ts` column and one column per role; numbers carry units; missing values are null; output is a grid with `ts`, `raw`, `confirmed`, plus a summary dict in grid meta. |
| AX0.4 | verified | Unit handling: Axon numbers carry units. Inputs are validated to be in the canonical SI unit for each role; the rule does not convert. |
| AX1.1 | verified | A Xeto lib (name per F6, recommended `aceiot.oba`) declaring each rule as a `Func` spec with its Axon source, parameter metadata from the card and documentation text. |
| AX1.2 | verified | Core Axon functions for the stages: held intervals and gaps, streak detection, elapsed-time confirmation, trailing mean. Write them as folds over rows so they are streaming-friendly. |
| AX1.3 | verified | Generate the lib's metadata (function docs, parameter defaults) from cards with a drift check; the Axon bodies are hand-written. |
| AX2.1 | verified | The three slice rules, then FC1–FC15, one Axon function per rule. |
| AX2.2 | verified | A short guide `packages/axon/docs/using-with-haxall.md`: reading history with `hisRead`, mapping points to roles by tags using the Haystack bindings from `spec/roles`, running a rule, writing results as a history or a derived point. |
| AX3.1 | verified | Decision recorded in the README: the Fantom pod provides (a) the packaging and binding of the lib, and (b) native Fantom implementations only of stage kernels that are too slow in Axon on long histories, exposed as Axon functions. Rule predicates stay in Axon so the rule page shows one readable implementation. |
| AX3.2 | verified | Benchmark Axon stage functions on a one-year, one-minute history before writing any Fantom kernel; write Fantom only where the benchmark justifies it. |
| AX4.1 | pending | Run the same Axon sources and vectors on Coldxall through a second harness target; publish results as a separate matrix column. |
| AX4.2 | pending | Any Axon construct Coldxall does not yet support is reported to that project, not worked around in rule code, unless the workaround is also idiomatic on Haxall. |
| AX4.3 | deferred | Offer the rule library's vectors to Coldxall's Axon conformance suite as real-world cases. |
| AX4.4 | deferred | Portal wording about Coldxall follows owner decision 4 while its repository is private. |
| AX5.1 | partial | Open-FDD family, APAR, VPACC, AIRCx. The GPL-licensed 2016 SkySpark APAR repository is not a code source (F3). |
| CDL0.1 | partial | Evaluate `jscott3201/open-control-library` (137 fault rules as CXF with vectors, Apache-2.0, early access) and its Rust engine: which of our rules it already covers, block vocabulary, vector format. Decide per rule family whether to link, to contribute, or to author our own. Record in `docs/evidence/cdl-prior-art.md`. Contact the maintainer (owner decision 6). |
| CDL0.2 | verified | Confirm by reading file contents that the Modelica Buildings Library has no Guideline 36 fault condition blocks (planning found only alarm blocks, by path). If any exist, use them as the reference. |
| CDL0.3 | verified | `packages/cdl/README.md`: the expressibility rules above, the input and output connector convention (one real input per role in SI, one boolean valid input per role, parameters as CDL parameters with card defaults, boolean outputs `raw` and `confirmed`), and the fixed sample period assumption. |
| CDL0.4 | verified | Depend on the published `cdl-model`, `cdl-cxf`, `cdl-blocks` and `cdl-exec` crates (0.2.0) from `../ace-cdl-explorer` for parsing, CXF import and export, and execution. |
| CDL1.1 | verified | Author FC1 and the flatline rule as CDL composites by hand; export CXF to `packages/cdl/rules/<id>.jsonld`. FC4 (state-change counting in a trailing hour) is the test of the counter and timer blocks. |
| CDL1.2 | verified | Validate each against the bundled CXF core vocabulary with `cdl validate`. |
| CDL2.1 | verified | `packages/cdl/generator/` (Rust, using `cdl-model`): translate an S4 logic tree and the card's pipeline stages into a CDL composite. Mapping table from each S4 operator to elementary blocks lives in `packages/cdl/docs/operator-mapping.md`. |
| CDL2.2 | verified | Generated output for the slice rules must be equivalent to the hand-built versions under execution (CDL3). |
| CDL2.3 | verified | Layout hints so the generated diagram is readable in `../ace-cdl-explorer`'s editor. |
| CDL3.1 | verified | Conformance runner: resample each vector to the fixed period, execute the CXF graph with `cdl-exec` (`cdl run graph.jsonld --inputs x.csv --dt <period> --trace`), and compare the boolean outputs with the expected series. Vectors with irregular sampling or gaps are run only where the valid inputs can represent them; skipped cases are reported as skipped, with reason. |
| CDL3.2 | verified | Results feed the matrix as the CDL column. |
| CDL4.1 | verified | Emit `.mo` for each rule using the approach in `../ace-s223-explorer/crates/cdl-modelica` (`Buildings.Controls.OBC.CDL.Interfaces` connectors, units, a `uses(Buildings(...))` annotation). |
| CDL4.2 | verified | CI check that generated Modelica translates with `modelica-json` (v2.0.0 at planning time) to CXF, and that the result is structurally equal to ours. |
| CDL5.1 | pending | Open-FDD family where expressible, APAR, VPACC (CUSUM), AIRCx. |
| CDL5.2 | pending | Publish the list of inexpressible rules with reasons on the conformance page. |

No numerical tests, native runners, remote workflows or publication were executed by this documentation audit. Existing receipts remain attributed to their actual authors/revisions.
