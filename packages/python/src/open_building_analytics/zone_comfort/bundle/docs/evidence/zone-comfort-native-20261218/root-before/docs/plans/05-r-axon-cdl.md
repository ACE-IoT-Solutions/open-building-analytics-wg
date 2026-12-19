# 05 — R, Axon/Fantom and CDL/CXF implementations

Workstreams R, AX and CDL. These start after the M1 slice has settled the spec, and reach the G36
AHU set at M3. Roadmap: [README.md](README.md). Shared implementation rules are in
[04-python-rust-sql.md](04-python-rust-sql.md).

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| R0 | Package skeleton and core | M1 | M | M3 |
| R1 | Slice rules and conformance runner | R0 | M | M3 |
| R2 | G36 AHU set | R1 | L | M3 |
| R3 | Remaining families and distribution | R2 | L | M4–M5 |
| AX0 | Runtime, harness and container | M1 | M | M3 |
| AX1 | Lib structure and core functions | AX0 | M | M3 |
| AX2 | Slice rules and G36 AHU set | AX1 | L | M3 |
| AX3 | Fantom pod | AX1 | M | M4 |
| AX4 | Coldxall conformance | AX2 | M | M4 |
| AX5 | Remaining families | AX2 | L | M5 |
| CDL0 | Scope, reuse and expressibility rules | M1 | M | M3 |
| CDL1 | Hand-built slice rules as CXF | CDL0 | M | M3 |
| CDL2 | Generator from the logic tree | CDL1, S4 | L | M3 |
| CDL3 | Verification by execution | CDL1 | M | M3 |
| CDL4 | Modelica output and Buildings library check | CDL2 | M | M4 |
| CDL5 | Remaining expressible rules | CDL2 | L | M5 |

---

## R

`packages/r/`. Native R (D6), no Rust linkage, so CRAN's vendoring rules never apply.

### R0 — Package skeleton and core

**Depends on:** M1. **Size:** M. **Milestone:** M3.

- [ ] Standard package layout (`DESCRIPTION`, `NAMESPACE` via roxygen2, `R/`, `tests/testthat/`,
      `inst/cards/`). testthat 3rd edition. Lint with `lintr`, format with `styler` or `air`.
- [ ] Decide the data idiom and record it in `packages/r/README.md`. Recommendation: `data.table`
      for the core (`rleid` for streaks, `frollmean` for windows, `shift` for lags), because
      elapsed-time confirmation is a run-length problem; accept data frames and tibbles at the
      public boundary and return a data frame. Use `slider::slide_index_*` only where a true
      time-indexed window is needed.
- [ ] `R/core-*.R` mirroring the stage names in `spec/semantics.md`.
- [ ] Public API: `oba_run(rule_id, data, params = list())`, `oba_rules()`, `oba_describe(rule_id)`.
      Timestamps are `POSIXct` in UTC.
- [ ] Card data copied into `inst/cards/` at build time with a drift check.
- [ ] CI job: `R CMD check` with no warnings on the current release and the previous one.

Acceptance: stage tests reproduce the numeric examples in the spec.

### R1 — Slice rules and conformance runner

- [ ] `R/rule-g36-mzvav-fc01.R`, `fc04`, and the flatline rule.
- [ ] `Rscript packages/r/conformance/run.R --rules <glob> --out results.json`.

Acceptance: slice vectors pass at Level 2.

### R2 — G36 AHU set

- [ ] FC1–FC15 and operating-state determination.

### R3 — Remaining families and distribution

- [ ] Open-FDD family, APAR, VPACC, AIRCx.
- [ ] A vignette that walks one rule end to end with the LBNL extract and base or ggplot2 graphics.
- [ ] Publish through r-universe; treat CRAN submission as a later owner decision.

Acceptance: installable from r-universe; `R CMD check` clean.

---

## Axon and Fantom

`packages/axon/`. Target runtimes: Haxall (4.0.7 at planning time, Academic Free License 3.0) and
Coldxall, our own Rust Haystack runtime with an independent Axon implementation.

Facts that shape the work: Haxall's open source tree contains no rule engine (the SkySpark Rule app
is proprietary), so rules ship as plain Axon functions that take a history grid and return a grid; a
host schedules them. There is no documented Axon unit-test runner and no official container image.

### AX0 — Runtime, harness and container

**Depends on:** M1. **Size:** M. **Milestone:** M3.
Goal: Axon can be run and tested headlessly in CI before any rule is written.

- [ ] `packages/axon/container/Containerfile`: Haxall at a pinned release on a pinned Java base,
      built with Podman. Record the image digest. Cache it in CI.
- [ ] Harness `packages/axon/harness/`: load a vector as a grid (Zinc or CSV), evaluate the rule
      function through `axonsh` (or the Haxall evaluation API from a small Fantom script), read the
      result grid, write conformance results. Decide between scripted `axonsh` and Fantom `HxTest`
      classes after a spike; record the choice.
- [ ] Define the data shape in `packages/axon/README.md`: input is a history grid with a `ts` column
      and one column per role; numbers carry units; missing values are null; output is a grid with
      `ts`, `raw`, `confirmed`, plus a summary dict in grid meta.
- [ ] Unit handling: Axon numbers carry units. Inputs are validated to be in the canonical SI unit
      for each role; the rule does not convert.

Acceptance: a trivial function (threshold comparison) is evaluated on a vector in CI and its result
is compared by the harness. Risks: Haxall startup time in CI; the harness batches all vectors into
one session.

### AX1 — Lib structure and core functions

**Depends on:** AX0. **Size:** M. **Milestone:** M3.

- [ ] A Xeto lib (name per F6, recommended `aceiot.oba`) declaring each rule as a `Func` spec with
      its Axon source, parameter metadata from the card and documentation text.
- [ ] Core Axon functions for the stages: held intervals and gaps, streak detection, elapsed-time
      confirmation, trailing mean. Write them as folds over rows so they are streaming-friendly.
- [ ] Generate the lib's metadata (function docs, parameter defaults) from cards with a drift check;
      the Axon bodies are hand-written.

Acceptance: stage functions pass the spec's numeric examples through the harness.

### AX2 — Slice rules and G36 AHU set

- [ ] The three slice rules, then FC1–FC15, one Axon function per rule.
- [ ] A short guide `packages/axon/docs/using-with-haxall.md`: reading history with `hisRead`,
      mapping points to roles by tags using the Haystack bindings from `spec/roles`, running a rule,
      writing results as a history or a derived point.

Acceptance: matrix column verified for FC1–FC15 on Haxall.

### AX3 — Fantom pod

**Depends on:** AX1. **Size:** M. **Milestone:** M4.
Goal: decide what "Fantom" delivers beyond Axon, then deliver only that.

- [ ] Decision recorded in the README: the Fantom pod provides (a) the packaging and binding of the
      lib, and (b) native Fantom implementations only of stage kernels that are too slow in Axon on
      long histories, exposed as Axon functions. Rule predicates stay in Axon so the rule page shows
      one readable implementation.
- [ ] Benchmark Axon stage functions on a one-year, one-minute history before writing any Fantom
      kernel; write Fantom only where the benchmark justifies it.

Acceptance: pod builds with the Fantom toolchain in CI; any Fantom kernel passes the same stage
vectors as its Axon equivalent.

### AX4 — Coldxall conformance

**Depends on:** AX2. **Size:** M. **Milestone:** M4.

- [ ] Run the same Axon sources and vectors on Coldxall through a second harness target; publish
      results as a separate matrix column.
- [ ] Any Axon construct Coldxall does not yet support is reported to that project, not worked
      around in rule code, unless the workaround is also idiomatic on Haxall.
- [ ] Offer the rule library's vectors to Coldxall's Axon conformance suite as real-world cases.
- [ ] Portal wording about Coldxall follows owner decision 4 while its repository is private.

Acceptance: both runtimes produce identical results on every vector, or each difference is filed.

### AX5 — Remaining families

- [ ] Open-FDD family, APAR, VPACC, AIRCx. The GPL-licensed 2016 SkySpark APAR repository is not a
      code source (F3).

---

## CDL and CXF

`packages/cdl/`. CDL is ASHRAE Standard 231 Control Description Language; CXF is its JSON-LD
exchange format. The free specification at obc.lbl.gov is the reference we cite.

What "as possible" means, decided up front:

- CDL is a streaming block-diagram language. It can express comparisons, boolean logic, hysteresis,
  timers and true-delay (persistence), counters, moving averages, unit delays, and CUSUM built from
  add, max and unit delay.
- It cannot express batch statistics over history (percentiles, quantile baselines, monthly
  aggregation), dynamically sized arrays, or text handling. Rules that need these are recorded as
  not expressible with the reason; they are not approximated silently.
- Missing-data handling in CDL has no null value. Each rule's CDL form takes an explicit boolean
  "valid" input per signal, and the card states this difference.

### CDL0 — Scope, reuse and expressibility rules

**Depends on:** M1. **Size:** M. **Milestone:** M3.

- [ ] Evaluate `jscott3201/open-control-library` (137 fault rules as CXF with vectors, Apache-2.0,
      early access) and its Rust engine: which of our rules it already covers, block vocabulary,
      vector format. Decide per rule family whether to link, to contribute, or to author our own.
      Record in `docs/evidence/cdl-prior-art.md`. Contact the maintainer (owner decision 6).
- [ ] Confirm by reading file contents that the Modelica Buildings Library has no Guideline 36 fault
      condition blocks (planning found only alarm blocks, by path). If any exist, use them as the
      reference.
- [ ] `packages/cdl/README.md`: the expressibility rules above, the input and output connector
      convention (one real input per role in SI, one boolean valid input per role, parameters as CDL
      parameters with card defaults, boolean outputs `raw` and `confirmed`), and the fixed sample
      period assumption.
- [ ] Depend on the published `cdl-model`, `cdl-cxf`, `cdl-blocks` and `cdl-exec` crates (0.2.0)
      from `../ace-cdl-explorer` for parsing, CXF import and export, and execution.

Acceptance: every card in the G36 AHU set has `implementations.cdl.expressible` set with a reason.

### CDL1 — Hand-built slice rules as CXF

- [ ] Author FC1 and the flatline rule as CDL composites by hand; export CXF to
      `packages/cdl/rules/<id>.jsonld`. FC4 (state-change counting in a trailing hour) is the test of
      the counter and timer blocks.
- [ ] Validate each against the bundled CXF core vocabulary with `cdl validate`.

Acceptance: three CXF files validate and use only standard elementary blocks, no extension blocks.

### CDL2 — Generator from the logic tree

**Depends on:** CDL1, S4. **Size:** L. **Milestone:** M3.

- [ ] `packages/cdl/generator/` (Rust, using `cdl-model`): translate an S4 logic tree and the card's
      pipeline stages into a CDL composite. Mapping table from each S4 operator to elementary blocks
      lives in `packages/cdl/docs/operator-mapping.md`.
- [ ] Generated output for the slice rules must be equivalent to the hand-built versions under
      execution (CDL3).
- [ ] Layout hints so the generated diagram is readable in `../ace-cdl-explorer`'s editor.

Acceptance: FC1–FC15 generate, validate and pass CDL3.

### CDL3 — Verification by execution

**Depends on:** CDL1. **Size:** M. **Milestone:** M3.

- [ ] Conformance runner: resample each vector to the fixed period, execute the CXF graph with
      `cdl-exec` (`cdl run graph.jsonld --inputs x.csv --dt <period> --trace`), and compare the
      boolean outputs with the expected series. Vectors with irregular sampling or gaps are run only
      where the valid inputs can represent them; skipped cases are reported as skipped, with reason.
- [ ] Results feed the matrix as the CDL column.

Acceptance: each generated rule passes its regular-sampling vectors at Level 2.

### CDL4 — Modelica output and Buildings library check

- [ ] Emit `.mo` for each rule using the approach in `../ace-s223-explorer/crates/cdl-modelica`
      (`Buildings.Controls.OBC.CDL.Interfaces` connectors, units, a `uses(Buildings(...))`
      annotation).
- [ ] CI check that generated Modelica translates with `modelica-json` (v2.0.0 at planning time)
      to CXF, and that the result is structurally equal to ours.

Acceptance: round trip holds for the G36 AHU set. Risks: Modelica tooling in CI is heavy; run it in
a scheduled job if it exceeds the PR budget.

### CDL5 — Remaining expressible rules

- [ ] Open-FDD family where expressible, APAR, VPACC (CUSUM), AIRCx.
- [ ] Publish the list of inexpressible rules with reasons on the conformance page.
