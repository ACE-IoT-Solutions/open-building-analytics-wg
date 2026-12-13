# F4 isolated contributor walkthrough

Executed 2026-12-13 in a detached worktree at commit
`93bf5c811e25144c7bc479aea998a6470e2374e9`, under
`/tmp/oba-f4-walkthrough-20261213`. The exercise used
[the contributor guide](../contributing-a-rule.md) and its pointed source files to add the
hypothetical `oba.ahu.pressure-above-limit` rule in **Python only**. No experimental card,
implementation or vector was added to the real catalog.

## What was added in isolation

- One draft JSON-compatible card, with existing SI pressure/run-status roles, an original 500 Pa
  illustrative threshold, explicit pipeline parameters and no claimed standard equivalence.
- Eight hand-derived cases: healthy, fault, equality boundary, missing pressure, missing fan proof,
  a persistence-breaking gap, equipment off and irregular sampling. Expected arrays and durations
  were authored from the guide's arithmetic before running the implementation.
- A handwritten Python predicate plus the four documented engine integration edits: import,
  `PREDICATES`, diagnostic-name entry and explicit preprocessing dispatch.
- Equipment/logic/timing figure references, notes, a matching symbol table, index regeneration,
  generated schema types and portal content. The equality vector killed a newly registered
  inclusive-comparison mutant.

An isolated uv environment imported the engine from the temporary worktree, not the root checkout.
Npm dependencies and Rust/WASM outputs were also built there. The existing disposable PostgreSQL
service at port 55432 was reused with its existing `acedrew` role and `postgres` database; no role,
database or database server was created. The guide's fresh-container credentials were clarified
so a reused service uses its actual DSN.

## Verified results

| Check | Observed result |
|---|---|
| Card, role, source, logic and index checks | Four cards validate; seven existing roles validate; source ids resolve; index matches. |
| New Python rule | 8/8 independent cases pass. |
| Full Python corpus in isolation | 79/79 pass: the new eight plus the unchanged original 71. |
| Original native implementations | Rust 71/71, DuckDB 71/71 and PostgreSQL 71/71 pass. |
| Corpus-bound matrix | Four fresh reports; nine original native language cells remain verified. The new row is draft with Python verified and Rust/SQL/R/Axon/CDL explicitly not implemented. |
| Comparison mutations | All eight mutants killed, including the new strict-to-inclusive pressure mutation by its boundary case. |
| Root lint gate in the temporary worktree | Ruff, format, type, authored-length and link checks pass. |
| Python/Rust test gate in isolation | 283 pytest tests pass, with 12 documented skips; Rust fmt/clippy and 11 native contract tests pass. The 11 PostgreSQL fragment skips from that invocation were separately exercised by a 22/22 dual-engine fragment run using the existing DSN. The remaining skip is the preserved legacy placeholder. |
| Web generation/build | Schema types, content, Rust output types, browser-domain boundary, unit tests, lint, formatting, WASM build and production build pass. |
| Full isolated Chromium gate | 12/12 browser checks pass, including the Python-only page and native vector admission regression. |
| Existing actual worker | All 71 independent vectors pass in compiled WASM. For 2000 warm samples, the full-gate cohort measured median 1.60 ms/p95 1.90 ms. The final focused rerun measured median 1.90 ms/p95 2.50 ms; both satisfy the existing 5 ms worker gate. |
| Python-only page | No worker starts, the missing-Rust message is visible, Python source is available and all five other language tabs show missing implementations. The rendered matrix shows one verified cell and five gaps. |

The full web gate used a dynamically selected private HTTP port 54160 so it could not reuse the
root checkout's preview. The temporary Playwright base URL and its local-origin assertion were
adjusted together. An initial run with only the base URL changed correctly exposed that test's
hardcoded 4173 assumption; all its flagged requests were actually local, not third-party traffic.
This port adjustment was not applied to the root configuration.

## Real integration gap found and fixed

At the pinned commit, the browser golden-vector selector visited every card, including a card
that correctly declared Rust absent. Its real worker test failed with:

```text
Unknown rule: oba.ahu.pressure-above-limit
```

The focused correction admits only cards with a Rust source path and a status other than
`not_implemented`, matching the page's existing capability guard. It does not use a list of
successful outputs as its oracle and does not suppress errors from a declared implementation.
A filesystem discovery regression covers missing, pending, implemented and verified metadata
states. It exercises the real selector, rather than merely repeating its Boolean expression.
Removing the selector guard made that regression fail by admitting the absent and pending fixtures;
the source was restored and the regression passed.

To prove that this does not hide missing kernels, the isolated experimental card temporarily
claimed a Rust source path and `implemented` status without adding a native kernel. The same
browser worker test still failed with `Unknown rule`. The card was restored byte for byte before
its final successful gates. This negative check and the 71 passing native vectors establish both
sides of admission: absence is an honest gap; an unsupported claim still fails.

The selector/regression correction and guide clarifications are the root follow-up changes.
The hypothetical rule and its end-to-end test remain exclusively in the temporary worktree.

## Separate S7 exit-status finding

A subsequent matrix CLI probe intentionally claimed both Rust and SQL on the isolated draft while
leaving those native registries unchanged. Fresh reports still verified all nine original native
cells and the new Python cell, but the new Rust/SQL cells were correctly marked `failing` because
no results existed for their claims. Despite those known failures, both `make conformance` and
`build_matrix.py` returned 0. The reports were fresh, so this was not stale-cache behavior.
This concrete fail-open gate was reported before any runner edit. The coordinated correction
writes the red artifacts and exits 1 for any failing cell; honest gaps still succeed. Repeating the
same isolated probe after the correction produced matrix exit 1 and `make conformance` exit 2,
with all reports fresh and the original nine native cells still verified. Seven actual matrix CLI
regressions cover fresh evidence, honest non-expressibility, missing reports/cases, stale evidence,
failed comparisons and a native implementation claim without a report.

A separate isolated Python probe removed the hypothetical rule's native dispatch. Before the fix,
its explicit `not_implemented` declaration still caused eight attempted failures. The runner now
skips only that declared status: the same probe exits 0 with all 71 existing cases passing and no
attempt of the absent rule. Changing only its declaration to `implemented` still attempts all eight
cases, fails all eight and exits 1 while preserving the original 71 passes. Five subprocess CLI
regressions also cover a `verified` unknown claim, an explicitly absent existing kernel and no
implemented selected cases. The combined focused suite passes 20 tests. All intentional claims,
dispatch removals and report changes were restored afterward.

[Structured before/after runner probes](f4-runner-contract-probes.json) preserve these outcomes.

## Preservation and limits

The root's complete spec/rule file fingerprint was identical before and after the experiment:

```text
6d14b97d7bf1a631c8ae4c5b2bc004556472eddcabbe7558a0b4927c03323ece
```

The root still contains exactly FC01, FC04 and the original flatline card. The isolated checkout's
existing three card/vector directories and spec had no diff from its pinned base. Changes carried from this walkthrough into the root were limited to the authorized browser-test
correction, runner capability/exit-status corrections, their tests and documentation. No rule math,
actual catalog card, vector or specification changed.

This is a local technical walkthrough of one Python contribution, not a publication of the
hypothetical rule, a review of all six language contribution paths, a package release or a claim
that the overall workplans are complete. Chromium was exercised locally; no new remote proposal,
review approval or merge of the experimental rule was attempted. The shared project's deployment
and follow-up CI are evidenced separately.

[Isolated page screenshot](f4-python-only-page.png) — experimental draft, excluded from the catalog.
