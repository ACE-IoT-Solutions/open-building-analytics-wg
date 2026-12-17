# OA browser aggregate: source review checkpoint

This branch adds dedicated WASM/worker/browser transport over the already
qualified native OA aggregate API. No scientific body, original expected value,
schema, card, registry or global capability was changed. The exact Level 1
profile remains separate from global NIM and SZVAV derived-state execution.

The [design and qualification runbook](../../plans/oa1-browser-aggregate-20261216.md)
records the new exports, bytes/text ingress, preflight order, duplicate physical
checks, aggregate-only ownership, original case publication, lifecycle and
download contracts. The direct first-proof driver and source tests are written
but **unexecuted**. There is no native/browser conformance, package or performance
claim for these new bindings.

Scoped Prettier, Ruff format and Rust 1.85 rustfmt parsed/formatted only owned
authored source. Full lint/types/test/conformance and the real WASM/export types
remain pending Root review. In particular, the retained old SDK does not expose
these new functions; it was neither patched nor replaced to manufacture a pass.

All original 101 hand-case files will be copied exactly by the metadata publisher;
the byte/string direct driver additionally selects five preexisting independently
frozen NUL controls and 18 explicit boundary guards. Its future 212 complete
positive responses do not replace the current installed 101-case route, actual worker/UI tests,
or real physical negative artifacts. Failed builds cannot produce runnable proof.

Primary old pkg/dist and all servers were left untouched. Their actual WASM is
86b0d2f2… (422367 bytes), with 6 pkg and 3,317 dist files. The separate qualified 351c
SDK remains external and unmodified as a bounded baseline for its existing APIs.
Full before/after retained-artifact inventories are outside the repository under
`/tmp/oba-oa1-browser-source-checkpoint-20261216`; their hashes and source pins are
recorded in `source-custody.json`. No original archive was rebuilt or rewrapped.

Root's first source review found uncaught detached/OOB byte-copy failures and
incomplete worker ownership invalidation after delayed RPC errors. Earlier
unexecuted checkpoints remain in Git. The repaired source routes copy failures
through the existing native strict-JSON refusal and terminates the actual worker
on every RPC error; a later explicit user action creates a fresh owner. Literal
host controls and fake-worker ownership tests are written, still unexecuted.

Ownership repair checkpoint: any RPC error terminates the actual worker and releases its retained export token, including delayed errors after a newer result. Recovery uses a new worker only on the next explicit action. RulePage uses a rule-ID key; an additional synchronous setup-scope watcher releases ownership on card-object replacement or availability change, and scope disposal releases it on unmount. Fake-worker tests establish lifecycle mechanics only. Detached/out-of-bounds byte views and revoked proxies are frozen host-boundary controls; no new artifact or scientific qualification is claimed here.

Scoped source checks are now recorded in `scoped-checks/receipt.json`: 2 publication tests and 8 presentation/fake-worker tests pass, along with frontend ESLint/Prettier/boundary and Rust 1.85 formatting. The wrong manifest-path launch and subsequent import-order format failure are retained; only import ordering changed. These checks do not establish native/browser conformance. Full types/build waits for the actual new SDK; no declarations were fabricated.
