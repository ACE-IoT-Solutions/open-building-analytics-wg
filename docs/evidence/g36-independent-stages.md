# Independent measurement windows and optional state gating

This receipt covers new Python, Rust and native SQL primitives on the separate PR8 workstream,
after classifier utility PR7 merged as `10f0078`. It does not implement new catalog rules or wire
production card adapters. Startup holdoff, mode-change suppression and commissioning integration
remain pending. Existing three-rule queries and their71 behavioral expectations stay unchanged.

The [machine receipt](g36-independent-stages.json) binds the current source files,25 hand cases,
SQL report hashes and observed checks. Corpus SHA256 is
`0d4e79d0ac0b16610e9321501c4b92003e21b8bc37a2cb66923cf00c6ce05301`.
Removing only the two new large-number cases reproduces the original23-case hash
`997ac3c2470db0aa2966bba75d7a9ae48614e163012465e9bb60d9e6d833d958`;
those original23 cases, including their expected values, were not rewritten.

## What is verified

All25 hand oracles match raw/confirmed series, exact summary fields and every diagnostic authored
in expected.json. They exercise independently configurable held-time averages, incomplete-window
warmup, irregular weighting, per-sensor missing holes, missing current operands with known past
means, fan/gap resets, optional state binding, unsupported/unknown state behavior, confirmation and
summary precedence. Supported-to-supported state transitions preserve an uninterrupted true streak.
Known unsupported running duration is excluded from active time; unknown state remains active and
uncovered. An absent state gate needs no state column.

Python's focused suite passes25 oracle cases and4 API tests. Rust's4 stage test functions include
all25 literals and compare the entire batch/streaming output at every chunk boundary: series,
summary, mean diagnostics and timeline. The native agent also observed27 workspace tests, strict
Clippy and locked Rust1.85 all-target checks. No post-arithmetic WASM check is inferred from an
earlier build; the subsequent integrated web gate is recorded separately below.

SQL executes the same shared views on DuckDB and PostgreSQL. Both25-case reports were independently
checked against the current expected files, including exact case inventory and declared means.
The focused SQL run passes68 tests, with2 additional subsecond-window checks passing separately.
SQL owns proof/domain decisions, all overlap/integration math, state eligibility, confirmation and
summary decisions. Python only validates/transports metadata and observations, selects one of three
fixed SQL test kernels, and renames diagnostic series. It never evaluates a predicate string.

The sources are `core/stages.py`, Rust `src/stages/`, SQL `stages/`, and
`packages/sql/harness/stages.py`. SQL tests are named `test_sql_stages.py` to avoid colliding with
the preserved Python `test_stages.py` during whole-repository collection.

## Arithmetic and API boundaries

Zero-width windows use the current value. Ordinary windows retain the established integral path
when `scale <= (f64MAX/2)/window`, where scale is the largest absolute positively overlapping held
value. Otherwise the implementation uses
`scale * clamp(sum((value/scale)*(overlap/window)), -1, 1)`; zero scale yields zero. The clamp bounds
floating roundoff in a convex mean, not sensor inputs. The original arithmetic path preserves the
original23 exact literals. New independent examples verify finite1e308 means and100 equally held
maximum-finite values without intermediate/final overflow. SQL guards unsafe products inside the
aggregate and uses an equivalent `window <=0.5` branch to avoid overflowing the safety threshold.

Status proof accepts any finite scalar/threshold; command proof and its threshold use0–100.
All implementations use strict greater-than proof, independent nonnegative windows, current-value
requirements and optional state eligibility. No semantic divergence was found for the common typed
configuration and observed corpus. Their callable surfaces are intentionally different: Python and
Rust accept handwritten stateless callbacks with typed role/window configuration; the SQL fixture
adapter selects three fixed kernels and canonical fixture roles/diagnostic names. Generic SQL views
are reusable, but a production card adapter and a shared stage-error wire envelope are not claimed.

A known PostgreSQL limitation remains explicit. A mixed extreme window containing1e308 and1e-300
can raise floating underflow in `value/scale`; the same probe returns a finite mean in DuckDB.
The receipt retains the actual probe. This batch does not introduce arbitrary magnitude rejection,
change the oracles, or claim complete finite-IEEE or finite-timestamp-domain portability. Resolving
heterogeneous extreme arithmetic belongs to a separately reviewed numeric/adapter policy.

## Integrated local gates and remaining work

After source freeze, the parent observed590 pytest passes and1 preserved legacy skip, plus the2
additional SQL subsecond checks. This is not represented as a fresh592-pass whole-suite run.
The same final gate passes27 Rust tests,69 schema fixtures, lint/types/cards, and71 cases on each
of Python, Rust, DuckDB and PostgreSQL with a fresh matrix. The production-build browser suite
passes15 tests. Worker median/p95 is0.20/0.40ms against5ms; slider-to-chart DOM median/p95 is
2.20/2.90ms constant and2.00/2.10ms alternating against16.7ms. Cohorts and budgets are unchanged.

These are local results. PR8 remote CI/publication remains pending. This receipt does not complete
SQL2/PY2/RS3, all15 G36 conditions, source lessons/datasets or the full workplan. The next integration
must explicitly preserve the old path and specify startup/mode/commissioning interaction before
new card implementations can claim those behaviors.
