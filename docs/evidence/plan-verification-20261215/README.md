# Workplan implementation and verification audit

The [later source qualification snapshot](../workplan-source-delta-20261216/README.md)
records the 117-card source and explicitly stale saved reports. The
[2026-12-16 integration delta](../plan-verification-integration-20261216/README.md)
records later native/browser qualification and remaining timing failures. It is
scoped to a separate integration branch; this audit's original base is preserved.

The full goal remains **incomplete**. This ledger audits main at
`0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385` on 2026-12-15. It covers the roadmap,
all six workstream plans and the [inventory](../../plans/rule-inventory.md).
The six companion ledgers enumerate all **257 original checkbox features**, with package evidence
and explicit remaining scope. Original plan checkboxes and runtime artifacts were not changed.

This is the current-base implementation-gap ledger. The older
[workplan-status](../workplan-status.md) retains historical checkpoint claims and is not a reliable
current breadth summary: its APAR-native-pending and Source 15-only statements predate admitted
implementations. Individual historical receipts retain their original value and limits.

| Ledger | Packages | Original checkbox features |
|---|---|---:|
| [Foundation](00-foundation.md) | F0–F8 | 41 |
| [Spec and conformance](01-rule-spec-and-conformance.md) | S0–S8 | 41 |
| [Catalog](02-rule-catalog.md) | C0–C11 | 43 |
| [Portal](03-learning-portal.md) | W0–W11 | 48 |
| [Python, Rust and SQL](04-python-rust-sql.md) | PY0–5, RS0–4, SQL0–4 | 41 |
| [R, Axon and CDL](05-r-axon-cdl.md) | R0–3, AX0–5, CDL0–5 | 43 |

`verified` means the stated scoped acceptance has concrete existing evidence. `partial` means
some artifacts/acceptance exist and remaining work is stated. `pending` means the relevant
implementation or main deliverable remains absent. `deferred` means explicit owner direction
puts the feature outside active execution. `needs-evidence` means an asserted outcome lacks a
matching inspectable receipt; never infer it from metadata or a green unrelated suite.
Every status is bound to the audited corpus. A language cell verifies vectors, not source review,
physical diagnosis, standards compliance, publication or the package's entire workplan.
These are educational reference screening rules, not commissioned controls.

## Current executable coverage

The [matrix](../../../conformance/matrix.md), [machine matrix](../../../web/public/conformance.json)
and [seven reports](../../../conformance/results) are authoritative for this base. This audit
recomputed the shared and all six implementation digests with `conformance.provenance.corpus_digest`;
all seven comparisons match. It counted statuses directly from the machine matrix and inspected
report result counts and all-passed flags; it did not rerun any numerical implementation.
The exact hashes/counts/checks are in the [audit receipt](audit-receipt.json). The matrix's recorded build
commit/dirty flag describes its production context; current digest equality is separately checked.

| Family | Planned cards | Current cards | Python/Rust native each | SQL/R/Axon native each | CDL native |
|---|---:|---:|---:|---:|---:|
| G36 multi-zone | 15 | 15 | 15 | 15 | 15 |
| Open-FDD | 89 | 21 | 21 | 15 | 0 |
| APAR | 28 | 28 | 28 | 0 | 0 |
| VPACC | 3 | 3 | 0 | 0 | 0 |
| AIRCx | 17 | 0 | 0 | 0 | 0 |
| G36 fan-coil | 5 | 5 | 0 | 0 | 0 |
| G36 single-zone | 14 | 14 | 0 | 0 | 0 |
| OBA originals/legacy | up to17 plus additions | 1 sensor flatline | 1 | 1 | 1 |
| Total current | inventory is approximate before crosswalk | 87 | 65 | 31 | 16 |

The SQL column accepts15 PostgreSQL Source profiles alongside16 portable canonical profiles;
DuckDB currently produces only the16 canonical profiles. Do not claim31 Source-portable rules.
Current matrix totals: **239 verified**, **240 not implemented**, **43 not expressible** cells
across522 cells. Python/Rust have22 native gaps each; SQL/R/Axon have56 each; CDL has28 native gaps
and43 expressibility refusals. Declared `not implemented` is an unfinished feature, even when
metadata/schema/refusal tests pass. The current 87 cards include draft catalog definitions.

| Report | Passed result rows inspected |
|---|---:|
| Python | 1,928 |
| Rust | 1,928 |
| PostgreSQL | 1,418 |
| R | 1,418 |
| Axon/Haxall | 1,418 |
| DuckDB | 1,005 |
| CDL | 1,005 |

## Roadmap acceptance

| Milestone | State | Evidence and remaining scope |
|---|---|---|
| M0 foundation | partial | Local foundation/spec/source gates accepted in scoped receipts; CI failure isolation, complete source audit and namespace reservations remain explicit tasks. |
| M1 vertical slice | verified | [Actual HTTPS receipt](../m1-live-acceptance.md) at20253be covers the3 pages,71 vectors,3 native columns and worker budgets. Later breadth did not replace this dependency gate. |
| M2 complete multi-zone content | partial | 15 native cards exist with named scoped agent reviews. Complete the15-by14 page acceptance audit and applicable per-rule dataset illustrations; no blanket full-G36 source verification is claimed. |
| M3 six-column G36 matrix acceptance | verified | Canonical 15 conditions plus flatline have6 verified columns with explained bounded profiles. Broader R/Axon/CDL family, distribution and content packages retain their own pending requirements. |
| M4 Open-FDD | partial | 21/89 cards and Python/Rust native;15 PostgreSQL/R/Axon. Remaining 68 cards and full83 pandas/six SQL-only differentials/publication remain. |
| M5 wider catalog | partial | APAR has28 Python/Rust native;VPACC3/unitary19 remain metadata-only;AIRCx absent at base;all 17 legacy retirements blocked. |
| M6 release1.0 | pending | No published packages/spec 1.0 freeze or all-language tag-release acceptance. Lessons accepted; quiz is owner-deferred and should not be silently reintroduced. |

The owner's accepted public Open-FDD and LBNL Buildings structural witnesses are sufficient for
their recorded scope. Acquiring a licensed guideline is not imposed as a new gate. Do not label
these witnesses full licensed Guideline36 verification. Quantitative source claims, defaults,
station bindings and every new original method still require their own evidence.

## Public and private checkpoints

The parent reports actual public 87 acceptance at deployed `d1ce2ade…`: 41 browser checks,
1,005 canonical worker outcomes and 16 CDL downloads. The supplied artifacts are locally prepared
at `/tmp/oba-public87-acceptance-20261215/docs/evidence/public87-acceptance`, on separate local
commit `0e732488097456c30042ba776bd98d795f8ea566`. That commit is **pending admission**, absent
from this audited base and not yet remotely reachable. Its intended GitHub location is
`https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/tree/0e732488097456c30042ba776bd98d795f8ea566/docs/evidence/public87-acceptance`.
This is a supplied local handoff, not a newly executed, merged or remotely accessible receipt. The [public portal](https://ace-iot-solutions.github.io/open-building-analytics-wg/)
is distinct from installed registry packages. Merge and verify the actual receipt before closing
later public acceptance rows. Do not relabel older149/162-browser receipts as this audit's results.

Private C6 work at `/tmp/oba-aircx-native-current-admission-20261215` targets104 cards/82
Python and Rust native rules with all 7 producers/full gates in progress. It is **pending admission**
and excluded from every count above. A separate354-case ECON6 hand corpus has peer CLEAR only;
it has no admitted native implementation or live acceptance. Neither checkpoint closes a package.

## Remaining execution batches

1. **Admit already prepared evidence and C6 separately.** Preserve public 87 exact receipt/commit
   and source identities. Finish C6 independent source/default/flowchart review,17 cards with
   seven vector kinds, Python/Rust native admission, all 7 current reports, full touched-language
   gates, installed artifacts, browser worker/refusal/performance and public acceptance. Verify
   the code-required economizer mapping rather than assuming it came with the kernels.
2. **Finish source-faithful Open-FDD breadth by inventory group.** There are68 missing cards at
   this base. Admit ECON6 only after actual native/source/clock/weather contracts and independent
   vectors are ready; hand corpus alone is not execution. Add sidecar/weather/as-of, procedural
   and summary contracts deliberately. Maintain83-twin pandas and89-rule SQL comparison ledgers,
   cause/explanations for differences, six SQL-only analytics and stable variant tables.
3. **Implement current metadata families.** VPACC needs commissioned native directional CUSUM;
   unitary19 needs native bound assessment/state/suppression handling. APAR needs the other four
   target implementations. For each language batch: native readable bodies, source review,
   independent vectors, stage/negative controls, lint/types/tests/conformance and current reports.
   Bind new capabilities only after they execute; update exact code/download/worker checks.
4. **Extend remaining targets and CDL decisions.** Bring SQL/R/Axon up to admitted Python/Rust
   breadth and audit DuckDB versus PostgreSQL separately. Implement expressible CDL graphs;
   preserve exact reasoned refusal for unexpressible profiles. Verify generated CXF/Modelica
   structure and actual engine traces without claiming numerical Modelica simulation.
5. **Complete legacy C8 and C10 in reviewable moves/behavior batches.** All 17 retirements remain
   blocked. Decide3 conceptual supersessions and14 originals; author SI definitions/cards and
   independent seven-kind vectors or explicit retirement reasons. Migrate callers/compat API,
   resolve4 historical variants and rollup/models/CLI destination, preserve custody and prove
   `legacy/` empty. Review causal relationship data/lesson and rollup package separately.
6. **Close content/page/crosswalk gaps.** Produce a15-by14 canonical page-definition ledger and
   extend it to every family; finish per-rule dataset/example acceptance, equipment schematics,
   text alternatives, source/default/variant checks and C9/OCL crosswalk. Run safe-notes/drift/
   symbol/typed-ingress acceptance and all maintained route/theme/keyboard/axe/budget checks.
7. **Close CI/spec acceptance evidence.** Preserve actual missing/stale/failing report rejection,
   missing-vector card failure, per-language failure isolation, nightly and monthly-run receipts;
   complete oracle/parity/mutation/operator/boundary review. Audit roles/extensions and remaining
   source hashes/links. Refresh review tables and matrix against the final exact corpus.
8. **Complete distribution and release.** Reserve approved namespaces, register r-universe,
   add the LBNL R vignette and all package changelogs/release checklist. Build/install every
   artifact outside checkout; publish the core crate before dependent CLI. Add tag workflows,
   Xeto/pod/SQL/CDL archives and exact conformance attachments, then freeze spec 1.0 only when its
   actual acceptance holds. Existing dry runs are evidence of preparation, not registry releases.
9. **Reaudit all features and phase acceptance.** Attach exact current source/receipt links for
   every remaining feature and milestone. An unchanged original checkbox or a passing metadata
   suite never establishes implementation completion. Retain owner-deferred quiz and held actions
   explicitly rather than claiming them done or asking again during authorized work.

[Owner decisions](../owner-decisions.md) hold old-portal archival, public naming/linking of the
private Axon runtime and external maintainer outreach. AX4 internal harness work remains pending;
public naming and external issue/vector offers stay held. Ordinary authorized implementation
continues. Approved names, Rust future home, MIT code/CCBY4 prose, original SCSS, Andrew Rodgers
R maintainer identity and ACE-led collaboration remain in force.
