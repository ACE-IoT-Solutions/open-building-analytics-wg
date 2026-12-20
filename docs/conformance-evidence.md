# Conformance evidence freshness and reuse

Evidence expires when an execution input changes, not when a build runs or a
commit is created. These reports test educational reference screening logic;
they are not formal proofs, source-review approval, or commissioned controls.

## Ordinary execution

`make conformance` uses `python -m conformance.incremental` around the existing
native runners. For global rules it selects only missing, stale, incomplete or
failed rule results. An unchanged passing selection executes no numerical
checks and leaves its saved report bytes untouched. SQL engine reports remain
separate; matrix verification still requires the applicable engine coverage.

New global reports carry `ruleDigests`, keyed by rule ID. Each digest binds the
rule's definition and vectors, that language's capability, selected shared
semantics and roles, runtime source, runner code, and dependency pins. Other
rules' definitions/vectors and other languages' capability declarations are
excluded. Teaching titles, review state and other display fields are excluded.
Paths and missing inputs are included explicitly, so deletion or later addition
of a dependency cannot preserve its previous fingerprint.

Portal/build metadata and cache-orchestration/storage code are not scientific
inputs. The actual numerical runners and comparison contracts are inputs.

Native module boundaries are conservative: a shared engine, family module,
harness, or runtime pin can invalidate several rules. R and Axon use shared
package function lookup, so their shared runtime source sets are wider than
individual leaf predicates. This is intentional; uncertain dependencies must
not be omitted to obtain a cache hit.
New adapter/resource dependencies belong in `conformance/evidence_inputs.py`,
with a mutation test proving that changes invalidate the affected evidence.

Named profiles retain their complete membership contracts. SZVAV, OA, CHW and CW fingerprints bind their own cards and source authorities rather than the
whole repository corpus. Their manifest is replayed as a unit when needed.
Already scoped installed-artifact profiles retain their existing fingerprints and
additional qualification requirements;
this cache does not manufacture those receipts or bypass their validators.

Axon and CDL run artifact-producing conformance as complete batches. Their
content-validated artifact store restores the exact generated graph/result
inputs needed by subsequent independent parity checks. Missing or corrupt
artifacts force a new native replay. Restoring artifacts is restricted to the
language's build directory and preserves extra files. Independent parity and
published-CLI validation steps still run as separate quality checks.

## Safety and migration

The wrapper fingerprints inputs before and after actual native execution,
validates report structure and membership, and publishes atomically. It never
adds a current fingerprint to an old report without rerunning its producer.
Duplicate, partial, failed, contradictory, runtime-mismatched and unknown-rule
evidence cannot obtain a passing cache hit. Failures remain failures in the
matrix and cause a nonzero command exit.

`cacheContext` also binds the native argv template and execution runtime.
Host Python/Rust versions and SQL database versions are checked before reuse;
container R campaigns supply their pinned runtime identity explicitly. Runtime
dependency and container pins remain fingerprint inputs. CI caches are merely
storage: restored reports go through the same admission checks as local files.

Reports without `ruleDigests` remain readable using the historical whole-corpus
freshness check. They require one genuine native replay to acquire scoped
evidence. The top-level `corpusDigest` remains a whole-corpus inventory and
legacy compatibility field; it does not expire a matching scoped rule result.
No historical qualification report is relabeled as a new run.

## Full replay and CI

`make conformance-full` forces the Python, Rust, SQL and configured named-profile
producers called by `make conformance` to run.
`OBA_CONFORMANCE_FORCE=1` also forces individual cached language/profile targets.
Scheduled CI sets this flag for the periodic full replay. Ordinary CI and portal
deployment restore saved evidence and reuse matching inputs. Package lint,
builds and other quality checks remain separate from numerical evidence reuse.

The R container qualification is an indivisible batch: it reuses a complete
matching campaign or reruns the campaign with retained receipt files. Its cache context includes
package test/tool and workflow inputs, so edited qualification checks also rerun. It does
not split installed-package custody checks into synthetic per-rule executions.

A direct example with a dedicated output file:

```sh
uv run python -m conformance.incremental \
  --language python --rules g36.mzvav.fc01 --out /tmp/fc01-evidence.json \
  -- python -m open_building_analytics.conformance --rules '{rule}' --out '{out}'
```

Run it again unchanged to see `executed 0`. Use a separate output for partial
selections: an output represents the selected campaign, not a merged archive of
unexecuted legacy rows. A missing cache or failed check triggers actual execution;
an unavailable native runtime remains an explicit error.
