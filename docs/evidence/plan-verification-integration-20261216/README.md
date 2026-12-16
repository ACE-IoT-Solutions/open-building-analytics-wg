# Integration verification delta, 2026-12-16

The full workplan goal remains incomplete. This supplements the
[257-feature audit](../plan-verification-20261215/README.md), preserving its
original base and historical claims. The accompanying
[receipt](audit-receipt.json) inspects integration commit c729182c; it checks
saved reports and current digests without rerunning scientific evaluations.
This integration is separate from main, public deployment and installed registry releases.

There are 116 cards: 15 multi-zone, 33 Open-FDD, 28 APAR, 3 VPACC, 17 AIRCx,
5 fan-coil, 14 single-zone and one original sensor rule. Global Python/Rust
coverage is 97 each, PostgreSQL 37, R/Axon 31 each and CDL 16. DuckDB covers
16 canonical rules; the PostgreSQL column does not imply DuckDB portability.
The separately admitted derived-only SZVAV profile covers 14 rules and 253
cases in each Python/Rust report. Its success does not change global capability
claims or close the preserved 363 legacy and 155 shared-policy witnesses.

| Scope | Current evidence | Remaining work |
|---|---|---|
| S7, PY3/5, RS4 | Seven global reports pass: Python/Rust 3,405 each, PostgreSQL 1,577, R/Axon 1,418 each, DuckDB/CDL 1,005 each; two derived-profile reports pass 253 each | Complete missing native targets and catalog scopes; current reports do not complete a language workplan |
| RS4.1 | Generic CSV CLI is included in the [combined qualification](../native-profiles-sql-portal-integration-20261216/README.md) | Broader procedural/aggregate profile routes require their own explicit contracts |
| SQL3 | Six additional native PostgreSQL screening rules are qualified in the combined batch | Remaining Open-FDD SQL and DuckDB implementations/differentials |
| C3 | 33 of 89 upstream identities represented, including four schedule profiles | 56 identities remain; full per-rule source/twin difference ledger and public acceptance remain open |
| C6, W3 | Actual native AIRCx and capability-derived economizer mapping are included in combined browser qualification | Other languages and all applicable teaching/dataset/publication requirements |
| C7 | Derived-state native Python/Rust and actual browser functional proofs exist | Preserved other scientific scopes, other languages, and passing timing gates |
| W8/W11 | Latest actual shipping WASM and full browser results are [qualified](../szvav-bank-capture-integrated-qualification-20261216/README.md) | Latest timing campaign fails budgets; no performance admission or deployment |

The immutable timing history consists of the original Value-owner campaign and
three changed-source campaigns: [typed owner](../szvav-typed-first630-20261216/README.md),
[input-map reuse](../szvav-input-map-first630-20261216/README.md), and
[shared scratch/direct capture](../szvav-bank-capture-first630-20261216/README.md).
Each retains its first 630 calls and cold samples. The latest has zero scientific
proof failures and exact exports but passes both timing budgets for only seven
of fourteen rules. Equality with the strict 5 ms worker limit fails; the observed
16.700000047683716 ms UI value also exceeds 16.7 ms. No unchanged artifact was
retimed to manufacture a pass. Further stage diagnostics are separate work.

OA-1 private Python/Rust candidates and their source witnesses are not admitted
in this base. Their proposed aggregate-only profile cannot be counted as a
sample-level native rule or the 34th Open-FDD identity here. RESET pending-opacity
is a separate draft experiment and cannot be credited from this integration.

M1's accepted dependency gate remains preserved. M2 content/illustration,
M4 catalog, M5 wider implementations/legacy reconciliation, M6 publication/spec
freeze and the remaining per-feature audit rows stay open. The owner deferred
quizzes and held old-repository archival, private-runtime public naming and
maintainer outreach. ACE-led collaboration and welcome to other organizations
are already documented in [governance](../../governance.md).

All rules remain educational reference screening logic, not commissioned
controls or evidence of adequate operation at a site.
