# openbuildinganalytics

Native R implementation of G36 FC01–FC15 and sensor flatline, with
explicit operating-state classification and independent held-window stage APIs.
A separate handwritten native family implements the 15 immutable Open-FDD
PostgreSQL source variants; it preserves their distinct screening semantics.
A separate handwritten APAR family implements all 28 `oba-apar-table-v1` rules
with explicit qualified hardware/context binding. Independent hand controls cover
context, per-role banks, clocks, arithmetic and Rule 28; all 351 original vectors
are checked independently for raw/confirmed/summary. Full five-field comparison
to frozen Python/Rust captures is additional regression evidence.

The original three M1 rules retain their separate legacy fold. Independent
hand vectors check the sixteen canonical rules; current and previous R runtimes
are verified separately.

`oba_run(rule_id, data, params = list())` accepts data frames, tibbles and
`data.table`s. For canonical rules, `timestamp_utc` must be finite, strictly increasing
`POSIXct` with timezone explicitly `UTC`; other columns use canonical role names
and SI units. Numeric nonfinite cells and nonnumeric evidence are unknown.
Canonical unknown outputs are logical `NA`, never healthy FALSE. Parameter types and bounds
are validated against packaged cards.

For APAR, `oba_run_apar(rule_id, inputs, binding, params = list())` accepts
explicit numeric UTC-second clocks and aligned typed columns, returning exactly
raw, confirmed, diagnostics, timeline and summary. The data-frame APIs accept
`apar_binding`; their APAR transport accepts homogeneous numeric clocks or exact
UTC text with `Z` or `+00:00` and up to nine fractional digits. Exact admission
checks precede binary64 projection. APAR does not
coerce POSIXct, numeric text or logical cells into numbers. Streaming refuses
before payload processing. These are educational reference screening rules,
not commissioned controls or field validation.

The result is a data frame with `timestamp_utc`, `raw`, `confirmed`. Its `summary`
attribute contains status, reason and elapsed active/covered/fault seconds;
`diagnostics` contains the actual operands at original observations; `timeline`
contains originals plus synthetic control events. The final row holds zero time.
`oba_rules()` lists native kernel identifiers; execution also honors the packaged
R capability status, so staged `not_implemented` metadata still refuses a known
kernel before inputs are processed. `oba_describe()` returns the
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

The owner-confirmed maintainer is Andrew Rodgers <andrew@aceiotsolutions.com>.
Publication follows the F7 release checklist.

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

The native conformance corpus contains 3,405 cases across 97 admitted rules;
`tools/check-utilities.R ROOT` separately checks 44 classifier and 25 stage cases.
The container exports source-family actual bodies during that same conformance
replay using `--diagnostics-out`, without running a second generic API pass.
The older `tools/dump-results.R ROOT OUT` exporter uses the generic DataFrame API
and does not dispatch the admitted family batch APIs. It never writes canonical
expectations; its double serialization uses 17 significant digits.

For `openfdd.fc1` through `openfdd.fc15`, the original UTC clock column is kept
before canonical preprocessing. Complete UTC ISO strings retain exact microticks,
including clocks that cannot be represented uniquely as binary64 epoch seconds.
Finite numeric epoch clocks require unique exact microtick reconstruction.
Source controls remain canonical SI and convert once into the pinned source wire
units. Source row windows, retrospective confirmation, FC4 completed-hour counters
and nullable/COALESCE expressions are distinct from canonical G36 semantics.
Missing measurements can produce literal SQL CASE false; Source coverage is not
a claim of physical sensor completeness and can exceed active time.

Source results retain the same data-frame columns, with `profileId`, `summary`
and nullable `sourceSummary` attributes. `oba_run_with_diagnostics()` executes the
same native fold once and adds real `diagnostics` and `sourceExecution` attributes.
The latter exposes wire operands, exact parameter literal text/type, override
keys, integer microticks, suppression flags and exact held totals. No generic
AST, SQL subprocess or other language engine performs this R evaluation.
`streaming = TRUE` raises a typed Source `unsupported_streaming` error; both APIs
remain batch APIs. The 413 frozen Source cases are additional to canonical1005.

The installed one-rule CSV CLI invokes the public API directly:

```sh
Rscript packages/r/conformance/evaluate.R --root . --rule openfdd.fc1 \
  --input history.csv --params overrides.json --diagnostics --out /tmp/source.json
```

It emits exact five Source core fields, plus captured fields when requested.
Empty Source output explicitly contains `sourceSummary: null`, even though R
removes a NULL attribute. Source NUMERIC summaries retain decimal strings.
Catalog capability promotion is separate from this native package implementation;
admission evidence labels any temporary catalog overlay used for report checks.

## Commissioned terminal performance screens

`oba_run_vpacc(rule_id, frame, vpacc_binding, params = list())` evaluates the three
VPACC channels with explicit own-terminal hardware, roles and commissioned
calibration. The result has `policyId`, `raw`, `confirmed`, `diagnostics` and
`summary`; all 17 diagnostic members are retained. It has no canonical timeline.
The dedicated API is batch only; generic `oba_run` routes refuse with
`oba_vpacc_batch_only` before accessing payloads.

`oba_run_vpacc_json(rule_id, request)` accepts plain scalar UTF-8 text, an exact
scalar `json` carrier or unclassed raw UTF-8 bytes. Its owned decoder preserves
NUL-bearing identities and decoded duplicate-last/null semantics, rejects
malformed UTF-8 and lone surrogates, and permits at most 127 nested containers
including the root. Typed R values retain strict classes and numeric kinds.
Clocks use independent exact microticks and the declared 60-second grid;
POSIXct and inferred occupancy/equipment are not accepted. Number output uses
locale-independent exact binary64 decimal values; text can exceed 17 digits.
These educational reference screens are not commissioned controls or field
qualification. See `spec/vpacc/transport.md` and the owned-codec R evidence.


## Native AIRCx completed-window API

The native AIRCx implementation exposes `oba_run_aircx` and
`oba_run_aircx_json` for the seventeen fixed conditions. Configuration-only
`oba_validate_aircx_config` and `_json` do not fabricate an observation table.
The seventeen capabilities are admitted together using the exact
`oba-aircx-pnnl27338-corrected-v1` policy and `packages/r/R/aircx-api.R` path.
Installed card availability governs execution; an unavailable condition refuses
before reading payloads. The generic `oba_run` API remains batch-only for these
conditions and directs callers to the dedicated completed-record APIs.

The APIs accept explicit ordered cohorts and original UTC calendar or decimal
microsecond strings. It retains complete records, observation eligibility,
calendar quality, sensor qualifications, real pending banks and interruptions.
It has no canonical raw/confirmed, timeline or implicit POSIXct projection.
The lexical route uses owned UTF8/scalar strings, decoded duplicate-last keys,
deferred numbers and a 127-container budget, following the pinned Rust transport;
this does not claim arbitrary external Python JSON parity. Pinned IANA2025b
resources cover all 598 declared zones without the host calendar database.
Results remain educational screening references, not commissioned controls.

## Installed observational tutorial

The original [LBNL command/position vignette](vignettes/lbnl-command-position.Rhtml)
plots the two packaged 240-row simulation crops, checks which assessment inputs
are absent, and then runs a separate four-row FC13 hand example. The source crop
has no qualified UTC clock or complete operating-state/mode-change evidence. It
is not evaluated by the detector, and its scenario label is not a computed fault.

In a package built with its vignette, open the installed self-contained HTML:

```r
tutorial <- system.file("doc", "lbnl-command-position.html",
                        package = "openbuildinganalytics", mustWork = TRUE)
utils::browseURL(tutorial)
```

The local qualification at source `341c259aec350035b17914dcc36d3088dd6c87c3`
used ordinary `R CMD build --no-manual`, installation, and `R CMD check --no-manual`
on R4.6.2 and R4.5.3. Both installed tutorials contain three embedded SVGs with
captions and text alternatives, including the separate hand-result plot. The
[retained integration receipt](../../docs/evidence/r12-root-integration-20261217/README.md)
binds that exact historical source and preserves the first missing-image failure.
This does not qualify every later package source or assert registry publication.

The `.Rhtml` uses the existing `knitr::knitr` engine and base graphics. The
qualification observed cached knitr1.52 without downloading/upgrading dependencies;
it did not require rmarkdown, Pandoc or a LaTeX engine. The maintained container
explicitly installs/checks knitr and records its actual version with the other
dependencies. The normal wrapper's build phase weaves vignettes; its later
`--no-vignettes` check flag skips reweaving, so full vignette-check acceptance must
use the separate ordinary check command above when that scope is being qualified.
Rendering exercises the existing hand example; freeze and review its source,
runtime and commands before any new qualification rather than rerunning it only
to refresh documentation.
