# Native Axon / Haxall AHU implementation

The implementation runs handwritten Axon FC01–FC15 and sensor flatline on Haxall4.0.7.
All1005 rule cases,44 classifier cases and25 independent-window hand cases are executed
in the compiled Xeto library. Rules are educational screening logic, not commissioned
controls. This native breadth does not complete the Axon workstream.
See [the Haxall usage guide](docs/using-with-haxall.md) for equipment binding and history I/O.

APAR has a separate handwritten batch boundary at `packages.axon.apar`, with explicit
AHU/context bindings and numeric, UTC-token and signed-nanosecond input APIs. Physical
card availability controls access; source presence alone does not enable a card.
The proposed normal APAR dispatcher and admission notes require a fresh reviewed
library/card witness and normal corpus qualification before any capability promotion.
The canonical history-grid interface and its DateTime subset below are separate.

The release ZIP SHA256/source commit and multi-platform Java image digest are pinned
in `container/runtime.json`. The built image's actual digest is recorded separately.
Only `oba-axon-ahus-20261214` containers are run, capped at1 CPU,768MiB,128 PIDs and no
swap beyond that memory limit. Evaluation is offline, read-only apart from temporary
files. No daemon, published port or persistent project database is needed. The image
build downloads only its pinned public inputs; the evaluation container has no network.

Run from the repository root, with Python3.13 and Podman available:

```sh
uv run python packages/axon/container/build.py --image-cache packages/axon/build/runtime/runtime-image.tar
uv run python packages/axon/harness/generate_lib.py --check
uv run python packages/axon/harness/build_lib.py
uv run python packages/axon/harness/contracts.py
uv run python packages/axon/harness/utilities.py
uv run python packages/axon/harness/utility_contracts.py
uv run python -m packages.axon.runner --rules '*' --out conformance/results/axon.json
```

For an isolated package tree, pass `--repository /path/to/input/repository` to generator,
contracts and runner, and explicitly use `--isolated-inputs` for execution against a separate input-only checkout.
Without that flag, the selected checkout must contain matching runtime source.
`OBA_REPOSITORY_ROOT` supplies the default input path. `generate_lib.py --check` is read-only.
The central `.github/workflows/ci.yml` runs `make axon`, checks source quality,
caches the pinned runtime ZIP/owned-image archive and admits only its successful
canonical report. A failed or cancelled Axon job explicitly fails conformance.
The package-local CI example is retained as historical integration guidance;
actual remote acceptance remains a separate gate.

## Runtime and metadata choice

The release's `axon` launcher evaluates scripts headlessly but does not expose an option
to load an additional library. `RunLibrary.fan` uses the public shell bootstrap/context
API to load `aceiot.oba` and evaluate a batch. The small Fantom file contains no rule or
stage arithmetic. The package-local empty fan.props marker is required for standalone
Fantom discovery; xeto.props marks the library work directory. This approach avoids HxTest and a daemon/API server. `--direct-source`
is a debugging alternative; the default runner uses the built Xeto library.

`src/*.axon` are the authored numerical implementations. `generate_lib.py` copies those
bodies unchanged into typed Func declarations and copies documentation, parameter
metadata, roles and pipeline bindings from the sixteen cards. It does not generate rule
math from card expressions. `build_lib.py` checks that the produced xetolib contains the
current declarations/metadata; CLI exit status alone is insufficient in this release.

## Data contract

Evaluate one equipment per call; rows are never sorted, interpolated or deduplicated.
Each public rule receives `(history, overrides)`: a history grid with `ts` and canonical
role-named columns plus numeric parameter overrides in their canonical units. Defaults,
role/unit/bound bindings and stage configuration come from generated internal card data.
Callers cannot rewire gates, remove mode suppression or widen the two-hour test bound.
Generic helpers are nodoc internals, not supported rule entrypoints. Haxall ignores
surplus call arguments; a third argument is never interpreted as configuration, and
compiled regression checks prove it cannot disable the mode gate or widen bounds.
`ts` must be UTC and strictly increasing. Canonical Pa, percent and second numbers retain
units at the input boundary; dimensionless/status numbers have no unit. Known mismatched
units are rejected, not converted. NaN/infinite and nonnumeric typed role evidence becomes null. Numeric text is converted
only by CSV adapters; native typed APIs never coerce text or Booleans. Missing required
columns, malformed parameters and invalid chronology are errors.

The current DateTime bridge supports millisecond-aligned physical timestamps and control
DateTimes. Finer values fail closed in both the CSV adapter and native helper instead of
being rounded/truncated. This spike does not claim the entire finite timestamp domain.
Internal elapsed arithmetic uses canonical numeric coordinates after unit validation;
`as` tags/untags units without converting values. Predicates keep their canonical units.

Output is a grid with `ts`, boolean-or-null `raw`/`confirmed`, native diagnostics, and a
summary Dict in grid meta. Expanded control-event rows are retained separately in meta;
public series contain original rows only. The harness serializes data/results and compares
independent hand oracles; it performs no predicate, window, timer or summary computation.
Pretty JSON number strings are decoded structurally as numbers by the transport adapter.

The legacy FC01/FC04/flatline fold remains separate from the independent-window fold.
New rules retain each measurement bank through holes in other roles, unsupported/unknown
state and mode suppression; proof off/unknown and oversized gaps reset banks and activation.
Stateless kernels distinguish current observations from independent processed means.
The classifier validates bindings/input shapes/order and computes topology natively.
Three fixed test kernel enums exercise the25 hand stage oracles; they are not an expression
interpreter or additional catalog rules. Haxall hx.math supplies pinned native sqrt.

Temporal state is a fold over ordered rows. The retained history is bounded to the current
window and its left anchor; activation and raw-true confirmation timers are independent.
The separate `tests/check_python_parity.py` is verification against Python, not a runtime
dependency or the source of golden outputs. Native unit/error and numeric stage examples
include the headless three-point threshold acceptance check.

## Scope and remaining gates

Actual local receipts bind the runtime image, built library, source/card inputs and results.
Generated scripts, runtime archives and local witnesses live under build/, which the
existing language provenance helper excludes. Before execution, guards verify the actual
owned image ID/current pinned recipe, source/bootstrap hashes, compiled library bytes
and current selected card metadata. A selected repository containing the package must
mirror the executing maintained source. Isolated input-only repositories are explicitly
labelled with sourceMirrorVerified:false and cannot serve as canonical admission proof.
These guards trust locally produced build witnesses; they are not remote attestation.
The canonical report adapter honors declared capabilities, rejects unknown implemented
claims/incomplete or duplicate cases and binds the unchanged report schema to the current
corpus digest. Normal mode requires matching source and card metadata; it has no isolated
input bypass. Shared integration, matrix/portal promotion, remote CI and distribution are
pending parent review.
This is a batch API; no new public incremental API or long-history performance claim is made.
The one-year benchmark and any justified Fantom stage acceleration belong to later work.
Additional runtime naming/linking and maintainer outreach remain owner-held; none is done.

Handwritten code is MIT; generated original card prose/metadata is CC-BY-4.0. The external
Haxall runtime remains AFL-3.0. See `LICENSE`, `NOTICE` and the pinned source records.

## Catalog compatibility

Schema 0.3 metadata includes the separate pinned Open-FDD PostgreSQL source
profile. Catalog/list/describe operations expose its definitions alongside the
canonical 0.2 cards; a definition is not a native implementation claim. Native
execution in this package remains the canonical 16-rule set. Source-profile
execution fails explicitly until a handwritten kernel and its evidence are
admitted. Declared unavailable cards are excluded from native conformance; a
claimed capability without a kernel must fail.

## Source-profile transport

The staged Source implementation adds102 handwritten `obaSource*` functions alongside
all83 existing declarations. These fifteen `openfdd.*` profiles follow their pinned
Open-FDD contract; they are separate from the sixteen canonical educational kernels.
The public Source adapter refuses cards whose Axon capability is absent. Positive
admission uses an explicitly labeled, temporary implementation-only catalog overlay;
this package change alone does not promote real catalog claims.

Source inputs use a columnar dictionary with original UTC ISO timestamp strings or
unique numeric microsecond coordinates. They bypass the canonical millisecond Grid
bridge. Numeric JSON output also bypasses the canonical numbers-as-strings decoder.
Equipment identifiers remain opaque CSV strings before the native one-equipment
check, including numeric-looking labels. Physical role cells are parsed separately.

```sh
uv run python -m packages.axon.harness.source_api --root /path/to/admitted/repository \
  --rule openfdd.fc1 --input observations.csv --csv --params '{"confirmationSeconds":0}' --capture
```

The ordinary API returns the frozen five fields. `--capture` additionally returns
actual numeric diagnostic series and typed `sourceExecution`, including exact integer
microsecond strings, literal text/kinds, resolved keysets, source fallback provenance
and suppression/held totals. No caller numerical AST or SQL is evaluated. Source
profiles are retrospective batch evaluations; `--streaming` is explicitly refused
before reading observations or parameters. See [the Source API contract](docs/source-profile-api.md).

## AX3 decision: packaging and typed binding

`aceiotOba.pod` packages the existing `aceiot.oba` Xeto archive and exposes
`ObaSession.run(ruleId, history, overrides)` to Fantom. Rule predicates, controls,
window arithmetic and classifier logic remain handwritten Axon. **The pod contains no
new numerical stage kernel.** The measured offline annual-batch profile does not establish
an unmet latency requirement; native acceleration would be a future measured deployment
choice with the same independent stage vectors, not an unfulfilled mandatory AX3 feature.

The pinned Haxall distribution supplies the actual Fantom compiler. The pod embeds the
byte-exact Xeto archive, MIT LICENSE, original-metadata NOTICE and fingerprints of every
loaded Axon function body. Installation refuses a different existing archive. The typed
session checks runtime version, loaded body fingerprints and qualified rule names before
calling the existing canonical Axon wrappers. The typed pod currently binds16 canonical
rules; the15 Source profiles retain their separate API described above. SI units, missing values, timestamps,
parameter bounds and immutable generated bindings retain their existing contracts.
The session is single-threaded; the pod is not a scheduler or a public incremental API.

Build/check from the repository root after preparing the pinned runtime image:

```sh
uv run python packages/axon/fantom/compile_library.py
uv run python packages/axon/fantom/build.py
uv run python packages/axon/fantom/check.py
uv run python packages/axon/fantom/parity.py
uv run pytest packages/axon/fantom/tests -q
```

Outputs are under `packages/axon/build/fantom/`: the real compiled pod, a tar.gz with
`lib/fan/aceiotOba.pod`, an empty `fan.props` discovery marker and notices, and source-bound
verification receipts. Extract the tar.gz into a fresh directory, change into it and run
`/path/to/haxall/bin/fan aceiotOba --describe`. The bundled library is installed into that
active Fantom environment before bootstrap. No source checkout or Python is required by
the installed pod. Its CLI accepts typed Zinc histories and override dictionaries;
JSON is only the job envelope, not a second numerical evaluator. Zinc null dictionary
members have Haystack's ordinary absent-tag semantics; use native typed numeric overrides.
The original-row series, diagnostics, native summary and expanded timeline are returned.

The actual pre-pod baseline used a non-leap 2026 UTC year, 525,600 one-minute intervals
plus its endpoint (525,601 samples), one CPU and 768MiB in an offline owned container:

| Existing Axon stage profile | Stage-call loop | Retained rows |
| --- | ---: | ---: |
| Legacy held mean / prune, 300s | 6.675s | 6 |
| Independent held mean / prune, 300s | 11.829s | 6 |
| Independent held mean / prune, 3600s | 86.984s | 61 |
| Elapsed confirmation, 1800s | 1.805s | 0 |

These are one cold timed run per case. The monotonic timer excludes JVM/bootstrap and
expression parsing; it includes Axon row construction, pruning, stage calls and endpoint
aggregation. Relative numeric coordinates correspond to the stated UTC origin; this is
not a benchmark of full annual history-grid ingestion, unit validation, all16 rules or
large-result serialization. Hand-derived counts/endpoints and source/image/library pins
are checked before and after each case. Reproduce with
`uv run python packages/axon/fantom/benchmark.py`; `--smoke` is explicitly not annual evidence.
The 180-second timeout is a resource limit, not a newly invented performance acceptance SLO.
See [the source-bound AX3 evidence](../../docs/evidence/axon-fantom.md).

The pod CI candidate builds with the pinned Fantom toolchain and executes actual standalone
case/contract checks. Remote CI and distribution acceptance remain separate from local
build/check results. Other-runtime work, names/links and outreach remain owner-held.

The build uses Fantom's documented [BuildPod](https://fantom.org/doc/build/BuildPod)
compiler interface; executable toolchain evidence comes from the pinned runtime, not the
version of the online documentation.
