# Staged operands: contract and presentation receipt

This patch adds **schema, validation and presentation only**. It does not add native input
eligibility evaluation, a current/processed runtime binding API, a numeric AST interpreter or a
new production rule. All six existing cards and their240 literal rule cases remain unchanged.
The [machine receipt](staged-operands-contract.json) records source/report identities and checks.

## Authored meaning and validation

The [additive0.2 contract](../../spec/staged-operands.md) distinguishes normalized current role
observations from independently processed window values. Qualified leaves require exactly matching
role/stage math symbols. Processed references require a declared independent window; warmup cannot
silently fall back to current data. Ambiguous unstaged references, invalid qualifiers, missing or
duplicate qualified symbols and stale presentation are rejected. Equal numeric dimensions divided
by one another type-check as a dimensionless ratio. These are type/presentation checks, not numeric
execution or proof that a physical ratio is assessable.

Optional inputEligibility is a separately typed Boolean expression and has its own equation and
graph. The contract specifies unassessed output for false/unknown eligibility, confirmation reset,
preserved measurement/fan history and active-but-uncovered duration; commissioning must not bypass
it. Those are frozen requirements for later native work, not claims that these runtimes implement
the new stage today. Staged cards must carry matching logic/eligibility presentation so the guard
cannot silently disappear. Current-only eligibility permits an empty independent-window list.

The portal helper displays qualified graph labels, rendered math and an explicit explanation of
false/unknown eligibility. A physical point hover remains bound to the same installed role. The
synthetic Node presentation test verifies that component independently; no current catalog card
opts into these new fields and no interactive native eligibility case is advertised as passing.

## Observed checks and preservation

The source/root review covers16 schema/helper/presentation files. The targeted pytest run passes
18 new staged-operand cases plus65 existing checks:83 passes in23.53s. Node passes five tests,
including the new eligibility equation/graph/unassessed explanation. `make lint cards` passes with
six cards,11 roles,69 classifier/stage fixtures,21 source records and12 LBNL source hashes.
Types, formatting, relative links and authored-file limits pass.

The tracked `rules/` and `packages/` diff against native baseline `57722c0` is empty; there are no
untracked rule/package additions. For every existing card, the complete result of analyse(card)
equals its parsed stored logic figure JSON exactly, including all presentation fields. This
independently verifies the helper's legacy rendering preservation, rather than merely accepting
successful schema validation.

Fresh Python, Rust, DuckDB and PostgreSQL canonical reports each pass all240 existing Level2
cases. The matrix has six rules and18 verified Python/Rust/SQL cells; no R/Axon/CDL implementation
is inferred. These checks establish regression evidence for current native rules, not native
execution of the newly described eligibility contract.

The production-build browser suite passes23 tests and its worker matches all240 cases. The fixed
2000-sample worker median/p95 is0.20/0.50ms against5ms. Full slider-to-chart DOM median/p95 is
2.50/2.70ms constant and2.40/2.50ms alternating against16.7ms. Cohorts and budgets are unchanged;
six SVG band paths retain3998 exact interval segments. Logs and hashes are recorded in the JSON.

This patch used targeted pytest plus complete current Level2/browser regression checks. It does
**not** claim a newly executed full1139-test pytest suite.

## Publication and remaining acceptance

Helper PR11 passed all seven CI jobs in run49201321849 and merged as `3f81d97`.
Prior FC05 has since passed actual public verification at `3bc43e5`; its separate
[public receipt](fc05-live-acceptance.md) covers240 worker cases and12 UI checks.

Native eligibility/current-versus-processed APIs and independently authored execution vectors
subsequently landed in the locally verified [FC06 integration](fc06-native.md). Those runtime
changes are separate from this historical schema-only patch. This receipt does not complete the
logic workstream, all fifteen G36 conditions or the full workplan.
