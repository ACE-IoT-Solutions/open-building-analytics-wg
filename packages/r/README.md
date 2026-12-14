# openbuildinganalytics

Native R implementation of G36 FC01–FC15 and sensor flatline, with
explicit operating-state classification and independent held-window stage APIs.
The original three M1 rules retain their separate legacy fold. Independent
hand vectors check all sixteen native rules; current and previous R runtimes
are verified separately.

`oba_run(rule_id, data, params = list())` accepts data frames, tibbles and
`data.table`s. The `timestamp_utc` column must be finite, strictly increasing
`POSIXct` with timezone explicitly `UTC`; other columns use canonical role names
and SI units. Numeric nonfinite cells and nonnumeric evidence are unknown.
Unknown outputs are logical `NA`, never healthy FALSE. Parameter types and bounds
are validated against packaged cards.

The result is a data frame with `timestamp_utc`, `raw`, `confirmed`. Its `summary`
attribute contains status, reason and elapsed active/covered/fault seconds;
`diagnostics` contains the actual operands at original observations; `timeline`
contains originals plus synthetic control events. The final row holds zero time.
`oba_rules()` lists only native implementations; `oba_describe()` returns their
packaged metadata.

The implementation uses `data.table` for owned input and event-row selection and
native R folds for irregular held-time windows and elapsed streaks. Fixed-row
`frollmean` would not implement the required time-weighted semantics. No Rust,
Python or SQL runtime implements any R predicate or stage. This first API is
batch-only; it makes no allocation-free or public streaming API claim.

Build-time metadata is copied by `Rscript packages/r/tools/sync-cards.R ROOT`;
`ROOT --check` verifies exact card bytes. This script never copies implementation
code. Roxygen2 generates NAMESPACE and help; testthat edition 3 supplies stage and
boundary tests. The conformance CLI reads existing independent hand vectors and
never writes expected outputs:

```sh
Rscript packages/r/conformance/run.R --root . --rules '*' --out /tmp/oba-r.json
```

The standalone container pins Rocker ARM64 R 4.6.2 and previous release
4.5.3 (previous minor series) by digest in `container/runtime-lock.json`. The 4.6.1 manifest is retained as historical metadata, not the required compatibility target. It uses only new `oba-*` images
and containers, resource caps and copied contexts; no host-workspace write mount
is needed. Runtime dependencies are ordinary R packages. The CI check matrix uses both pinned runtimes; current R reports alone feed the
conformance matrix, while previous-minor reports remain separate evidence.
Remote CI acceptance and r-universe publication are separate admission/distribution work.

Code is MIT; original card prose is CC BY 4.0. Packaged notices and unmodified
cards retain source attribution. `inst/NOTICE` describes the reuse boundary.

Run `bash packages/r/container/check.sh 4.6.2 /tmp/oba-r-current` and
`bash packages/r/container/check.sh 4.5.3 /tmp/oba-r-previous` for capped, isolated
package checks and conformance receipts. The script removes only its own named
container and temporary context; it keeps its uniquely named build image.

The draft uses a reserved `maintainer@example.invalid` check-only placeholder.
A public Git author identity is not treated as consent to maintain or publish
the R package; real maintainer metadata and distribution require the owner choice.

Before building, run `Rscript packages/r/tools/sync-cards.R ROOT` to refresh
packaged cards and the deterministic source/card/helper SHA256 manifest. The
container wrapper performs this build step. The conformance CLI checks the
installed manifest against its selected root, actual installed function bodies
and packaged card bytes before evaluating or writing a report. Missing or
mismatched provenance fails closed even when package versions match.

`oba_classify_operating_state(binding, inputs)` accepts the frozen explicit
classifier binding and a list of numeric Unix-second `timestamps` plus aligned
named `columns`. Numeric text and booleans remain missing at this typed boundary;
CSV parsing is a separate transport operation. Dynamic endpoints and ambiguous
coincident table states remain explicit, with no topology or equipment inference.

`oba_evaluate_stages(inputs, config, predicate)` exposes the independent-window
primitive with an optional state gate and handwritten callback. Window banks are
independent; missing current measurements block assessment even when a previous
mean remains known. This primitive API omits startup/mode/test controls; production
rule plans bind those controls from canonical card metadata. Callbacks receive
distinct current and processed vectors. Caller column names are retained in
those vectors, including `timestamp_utc`; observation timestamps remain a
separate typed input. No generic numerical AST is evaluated.

CSV timestamps must match the complete UTC ISO form, including the entire
clock and either Z or +00:00; trailing text and duplicate timezone syntax are
rejected before R timestamp conversion. Ordinary fractional seconds are retained.

The conformance runner checks existing 1,005 independent cases;
`tools/check-utilities.R ROOT` separately checks 44 classifier and 25 stage cases.
`tools/dump-results.R ROOT OUT` writes observed diagnostics/timelines for comparison,
never canonical expectations. Its double serialization uses 17 significant
digits so differences are not hidden by JSON presentation rounding.
