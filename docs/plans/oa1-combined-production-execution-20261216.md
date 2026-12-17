# OA-1 combined production execution plan — source only

This supplements the reviewed 188-line admission plan. It does not authorize or
apply metadata activation, evaluation, packaging or publishing. Planning source:
`2c635d70`; read-only combined integration: `a0e4a2816e45421d90d900c68645c57aa5c779c5`.
The latter includes qualified APAR R59 and current portal work. Its clean status
and exact OA preimages are saved in
`docs/evidence/oa1-combined-production-execution-plan-20261216/_generated/read-only-combined-inventory.json`.
No retained integration file was changed to prepare this plan.

## Source checkpoint and exact physical activation

Root first integrates the reviewed OA source/evidence through `2c635d70`, preserving
APAR R custody and hot-UI source on the combined branch. Capture the actual new
combined head and diff; do not reset it to this older OA branch or substitute old
single-language qualification fixtures. Confirm all 1,251 authority pins, the
historical contract/definition/index and all existing profile memberships before
any activation. Merge conflicts involving scientific sources or pins stop work.

Only then apply the three literal files from the `0ad76932` proposal directory,
after checking BOTH preimage and proposed SHA-256 against its projection ledger:

| Normative file | Required preimage | Exact postimage |
| --- | --- | --- |
| `rules/openfdd/oa-1/card.yaml` | `c5f02312c3d556d4ae851ad4c5d4063572c24f483887996df4852d05f172d35e` | `9dd056d77773926c3b6e7d15df0db9a22792a35c4cad65282559b754bf993a07` |
| `spec/evaluation-profiles/_generated/oa1-aggregate-v1.json` | `b315d126663103ed96810bf5affa8a2eb887daf54131ac51e64bee826efda6f9` | `8aec5a684cdcf06924db26b3f03e93bf6555885419988e09932cd678e4533186` |
| `spec/evaluation-profiles/registry.json` | `f23bf26b3217028590213128082f06933c2ff06f69f21432add88e43e0e8a2d7` | `3fc7419cef99bf1fa9802762dbdadb237d4c7cbf0c83dabba2bc3decf3db6fbe` |

The card enables only Python/Rust profile paths; all six profile references become
current. Global OA remains six-language NIM, other four profile languages NIM;
card draft status and aggregate-only Level 1 remain exact. The manifest changes
only availability; registry changes only this profile reference. If combined
registry bytes no longer match the required preimage, stop for a reviewed additive
projection instead of overwriting another profile. No generator reruns the corpus.

Regenerate only owned package mirrors/resource inventories using normal package
preparation. Record every generated delta separately from these three normative
mutations. Check APAR R59/current SZ/FCU/Schedule/RESET gates remain unchanged,
and retain fixed-six source-screening scope, 363 condition and 155 open operational
obligations. OA closes none of those state-series obligations.

## Honest default and unavailable test coverage

- Rust `oba-rules/src/minimum_oa/mod.rs::unavailable_tests` must become qualified
  default tests: exact named preflight succeeds; unknown selector gives the full
  `rule_identity` envelope before poison input; invalid UTF-8/JSON gives full
  `strict_json`. No fake cfg(test) availability flag. Keep original NIM precedence
  in actual separately packaged physical unavailable variants.
- `oba-cli/tests/minimum_oa.rs` already derives its boundary expectation from the
  compiled physical card. After activation it must actually take the qualified
  selector/strict-JSON branches; preserve missing-file and raw-invalid-UTF8 tests,
  exact stdout/refusal exit 1 and empty stderr. Add valid-selector/missing-file
  I/O outcome and multiline/invalid-numeric raw-file fidelity controls as needed;
  generic CSV routes must still refuse OA before opening their inputs.
- Python public gate/build/error tests retain missing installed bundle beneath a
  checkout, exact development layout, sdist-owned closure and known-error mapping.
  Add actual qualified default preflight/selector/poison controls; preserve owned
  unavailable data fixtures, not a monkeypatched positive gate.
- `test_complete_unavailable_metadata` currently checks the real default as
  metadata-only. Split into real qualified-default assertions and an explicit
  owned NIM fixture. Never weaken the validator to satisfy the obsolete default.
  `test_capability_unavailable_and_not_classifier_contract` must pass the exact
  language to `capability_identity` and first prove its unmutated baseline passes;
  otherwise a missing language could vacuously make all mutations fail after
  qualification. Keep other-language NIM, aliases, type and attribution negatives.
- Existing owned profile fixtures already model both physical states, including
  all seven out-of-index validator dependencies. Preserve their exact copy ledger
  and mechanics-only report labels. R has no OA evaluator/default admission test
  to enable: its OA profile stays NIM. Its global report may need a fresh digest
  after card/source changes, without adding OA aggregate execution.

## Fresh normal source report routes

Use a uniquely named Python 3.13 environment and the actual freshly built Rust
1.85 CLI; record executable/module paths and source commit. Commands after review:

```text
python -m open_building_analytics.conformance --profile openfdd-minimum-oa-postgres-16b34032-v1 --out PY_REPORT --diagnostics-out PY_CAPTURE
oba-cli profile-conformance --profile openfdd-minimum-oa-postgres-16b34032-v1 --out RUST_REPORT --diagnostics-out RUST_CAPTURE
```

The CLI bridge's Python environment must import the same combined source adapter,
while native Rust evaluations use the captured compiled CLI path. Each normal
report contains exactly 101 Level 1 members: 89 aggregate and 12 declared source
refusals, all seven kinds. Compare all keys/types/nulls/exact decimal strings and
all declared error fields/messages. Preserve full API outputs and exact Rust
stdout/stderr/exit per literal whole-file input. A refusal passes only with exit 1
and complete matching envelope; success requires exit 0. Reject noisy/multiple
JSON, missing/foreign/duplicate/stale members or inputs and changed digests.

The five public NUL controls and 57 frozen extras remain separate qualification
receipts, never extra report members. Each artifact's baseline106 is 101 science
plus five complete NUL controls. For extras preserve **41 full / 16 partial**
assertions; healthy alias checks prove acceptance only, not hidden precedence.
The partial controls assert their predeclared code/path/schema/nonempty-message
scope; never label all57 complete-envelope or internal-number-state proof.

## Actual combined artifact qualification and physical negatives

Build new artifacts from the exact combined qualified source, not from earlier
per-language overlays. Use existing owned checkout/target and new attempt output
directories, preserving every first failure and used binary before target reuse.

Python: 3.13 actual sdist, safe extraction under a checkout, wheel from that sdist,
isolated noneditable install. Audit exact normal importable module paths against
source (including six `_oa1_candidate` helpers and shared codec); audit the 1,254
bundled closure inputs separately. Hook staging must cover every closure input.
Record imports/site-packages, distribution hashes and every installed member;
run the immutable106 and57 through the installed public API outside source paths.

Rust: pinned 1.85 actual packaged `.crate`, safe extraction, external consumer
against extracted source, strict build gate and runtime identity. Also build and
capture the actual CLI from the combined qualified source. Run106/57 through the
external public API, and whole-byte101 through the real CLI. Preserve their
separate route evidence; serialization of Python dictionaries proves no Rust
wire-key-order claim. Verify escaped surrogates, -0/underflow/exponents and depth
controls retain original request bytes; do not parse/reencode ingress.

Rebase the prior 14 Python installed DATA controls and 14 actual Rust package
variants onto this new combined baseline. Restore original data after every
Python control; record source/data before/post pins and poison that would fail if
selector/payload/file were examined early. NIM, missing closure, foreign profile,
wrong units/default/level/path/authority/reference/output and mirror divergence
must stay unavailable. Preserve a genuine metadata-only card/manifest/registry
triple; do not retain the old harness assumption that ROOT still supplies NIM.
Every variant is physically captured and differs only by its declared mutation.
Rust missing/stale strict build refusals have zero API calls and no invented
runtime envelope. Compile variants in one owned target with binaries archived
before overwrite; preserve exact artifact/delta/lock/toolchain provenance.

## Quality, matrix and portal review boundary

Run full touched-language quality, native tests and required conformance after
source/metadata settles: Python Ruff/format/Pyrefly/pytest with explicit required
PG/AX environments and skip attribution; Rust1.85 fmt/strict clippy/tests. Keep
APAR R/VPACC distinctions and regenerate only reports whose actual digests changed,
using actual runtimes. No digest restamping, old SDK reuse or source-vector edits.

Build disjoint OA profile cells only from complete current101 reports. Python and
Rust can be verified **at Level 1**; SQL/R/Axon/CDL remain NIM. Existing global
`.languages` cells remain NIM for OA and other rule statuses stay truthful. Keep
profile reports rejected by both global loaders and direct matrix callers.

The current `ConformancePage.vue` displays only global cells; it does not yet
render profile evidence. Add a separately labelled “OA aggregate profile —
Level 1” table with profile/output IDs, all six language statuses, exact101 counts,
reasons and report/download links, leaving the global table intact. Use typed
additive optional profile metadata rather than assuming all profiles have SZ's
`stateScope`; test actual current generated matrix data, unavailable/missing
reports and narrow/mobile accessible table behavior. No state, raw/confirmed
series, inference, browser Evaluate button or OA WASM binding is implied.

Final independent review checks combined source/physical bytes, full106 bodies
per actual artifact, extras' honest assertion scopes, unavailable/build priorities,
current101 reports and matrix/portal Level1 isolation. No publishing, registry
publication, deployment, performance acceptance or commissioned-control claim is
part of this plan. This document changes none of the three live files.
