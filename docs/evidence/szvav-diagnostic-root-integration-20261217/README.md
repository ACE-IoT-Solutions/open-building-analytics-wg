# Reviewed diagnostic source integration

This branch integrates the reviewed source from `f543f02e` and the functional
URL adapter from `74d79f15` onto the verified portal checkpoint `1e92e73a`.
Native code, ABI, schemas, rule cards, scientific fixtures, source expectations
and timing budgets are unchanged. Source application receipts list exact matched
preimages and postimages. No diagnostic or timing run is claimed here.

Root source checks pass: all199unit tests (including50synthetic diagnostic
controls), production typecheck, strict diagnostic TypeScript, full ESLint and
format checks, plus the maintained lint/type/file-length/link entry point.
The first192test checkpoint predates the seven URL adapter controls. Raw quality
output is retained; the initial typecheck banner is in the tool transcript.

Two parent review findings were fixed before execution. Complete spans now require
an independent per-RPC outcome/stage contract, rather than merely balancing the
spans that happened to remain. CPU profiling stops only after final cleanup is
observed; failed quiescence is explicitly uncredited. The actual source and
mutant/ordering controls are preserved in the
[source checkpoint](../szvav-diagnostic-prelude-source-20261217/README.md).

The functional test helper removes only the old diagnostic instance query before
reusing an actually observed worker asset. The fresh constructor assigns a new
UUID; ordinary asset URLs and all other raw query components remain unchanged.
No scientific response or cached answer supplies that identity.

Next gates are an explicitly built instrumented artifact, unchanged production
WASM custody and actual functional/output/window/ownership checks. A separate
quiet630campaign remains pending. The4096-event recorder is adequate for its
fixed endpoint but can overflow during100k/all-window functional tests; those
runs establish output behavior and receive no complete-capture credit.
Historical SZVAV budget failures remain failed, and private Rust-stage hooks are
still a proposal. These are educational screening rules, not commissioned controls.
