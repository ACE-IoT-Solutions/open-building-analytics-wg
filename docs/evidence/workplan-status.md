> Historical checkpoint ledger: later admissions supersede some breadth/pending claims. See the [2026-12-15 exact-base verification ledger](plan-verification-20261215/README.md); original checkpoint text and receipts below are preserved.
# Full workplan status audit

The overall objective is **incomplete**. M1 remains accepted at deployed
20253be61100e20afaf641cf15a630e8cb5e2b68; M2–M6 retain the open requirements
below. The retained canonical published baseline `5b67173` has 16 reviewed 0.2 cards,
1,005 canonical cases, 20 roles and 96 verified language/rule cells across
Python, Rust, SQL, R, Axon and CDL (seven reports including both SQL engines).
[Actual public CDL acceptance](cdl/public/acceptance.md) verifies all 16 pages,
16 exact full-code copies,1,005 worker outcomes and16 original downloads.
The [playground public receipt](playground/live-acceptance.md) retains nine
actual checks; the expanded local Source workload additionally exercises20distinct native rules, with its separate scoped acceptance below.
[ASCII transport](ascii-csv/live-acceptance.md) and both installed-wheel loaders
retain their separate public/package evidence. All 14 lessons pass 19 actual
public checks at `0306134`; C11 review/tone tooling merged in PR 28.
[Modelica structural acceptance](cdl-final-compatibility/linux/acceptance.md)
passes all 16 complete roundtrips on actual pinned Linux tools; PR 29 merged
at `1dc28c6` after both normal and external-tool CI passed. No numerical
Modelica simulation is claimed. Diagram placement/host integration remains
separate; broader catalogs, release/distribution and other package gates stay open.
[Owner decisions](owner-decisions.md) retain the archive, private-runtime publication and
maintainer-outreach holds. ACE-led collaboration and ordinary repository review are documented
in [governance](../governance.md); learner quizzes/results/receivers/analytics are deferred,
and the existing static question bank remains an unused draft.

The isolated APAR metadata0.4 admission adds28 draft definitions and351 cases to the existing31/1418 catalog, for59 definitions and1769 cases. Existing Source five-target capabilities and all prior normative rule bytes are preserved. The seven actual existing-native reports remain separately scoped; successful existing kernels do not verify APAR. F8 and AX3 retain their own audit states below.

“Acceptance verified locally” means the package's stated local artifacts and acceptance are evidenced below; it does not complete unrelated packages or imply remote publication. “Local evidence” records checks without closing the package's remaining tasks. “Partial” means an explicit task remains incomplete. “Pending” means the main deliverables or authoritative evidence are absent. Reports must match the current corpus digest; edits invalidate older reports. Concurrent work can make this audit stale, so re-inspect before closing any requirement.

The [first-five-lesson phase](learning-live-acceptance.md) is accepted publicly atde1ab7b: five source-reviewed authored lessons, ten stable sections, five actual native demos and a card-derived operating-state view pass seven actual HTTPS checks. Nine additional source-reviewed lessons merged in PR26 after104browser checks; all fourteen pass19actual public checks at0306134 ([receipt](w5-later-lessons/live-acceptance.md)). C11 review and descriptive tone tooling merged in PR28. C2/M2 retain broader dataset/page gates. This teaching-only batch changes no normative card or expected output.

The [FC13 LBNL illustration](lbnl-illustration.md) is accepted publicly at946750d with three actual HTTPS checks, four byte-reproduced CSV crops, retained offset-free clocks and explicit missing-assessment evidence. Other matching-condition illustrations and unresolved bias identities remain open; C2 is not closed.

The [library and agent catalog](library-agent-integration.md) is locally accepted with77
full-browser checks plus a mounted-path check. It publishes16real cards and two actual
families; the200-record metadata benchmark is synthetic performance evidence. Broader
catalog/native-family coverage remain separate. Public catalog acceptance at7898a1c
passes eight actual HTTPS checks; see [evidence](library/live-acceptance.md).

The native Axon admission extends the current local matrix to80 verified cells
(six runtime reports,1,005 cases each). Its global gates pass3,642 pytest cases
with one historical skip,51 Rust tests and77 rejected mutants. R public acceptance
at ec01d4c covers64 native cells and sixteen exact R source copies; see
[R public evidence](r/live-acceptance.md). These revision-scoped results supersede
earlier counts for the Axon admission without closing unrelated workplans.

## Package evidence and remaining acceptance

| Package | State | Current evidence | Remaining acceptance / limitation |
|---|---|---|---|
| F0 — Baseline and cleanup | Acceptance verified locally | PR1 merged as cd1920f; behavioral comparison and baseline92pass/1skip; final legacy98pass/1skip; isolated committed checkout stays clean after locked sync/tests | Historical flat variants were preserved after comparison proved they differ; no algorithms were silently deleted. Receipt targets9117aee, not a future revision. |
| F1 — Monorepo restructure | Acceptance verified locally | Byte-preserving layout PR2 merged as22e2272; canonical legacy home/import compatibility completed in merged PR3; clean-checkout receipt and seven passing PR3 CI jobs | Clean checkout and package tests are revision-scoped; later native languages retain their own implementation gates. |
| F2 — CI gates | Partial; current targets pass | PR33 and main all 11 checks pass, including both pinned R versions; PR35 adds a passing actual Fantom workflow. The single initial main browser timing failure and unchanged rerun are [retained](source-native-admission/combined/generated/main-ci-89d6011/failure.json) | Full nightly and failure-injection coverage remain separate gates. |
| F3 — Licensing, attribution and notices | Acceptance verified locally | Owner-approved MIT code/CC BY4 prose; source/import/license audit; retained dependency notices staged in browser; fixed wheel/sdist and wheel-from-sdist contain exact LICENSE/NOTICE | Applies to current imported material and inspected Python/browser artifacts; future imports and release archives require their own notice checks under F7. |
| F4 — Agent and contributor instructions | Acceptance verified locally | AGENTS.md=CLAUDE.md, contributor guide and PR checklist; isolated Python-only walkthrough passes8new/all79Python and12browser checks; capability and runner corrections shipped in accepted M1 | Experimental rule remains isolated and unpublished; later-language contributor paths retain their own walkthroughs. |
| F5 — Upstream sync tooling | Partial | Exact upstream pins and file hashes; reproducible89draft sync, tooling tests, drift comparison and monthly issue workflow | Behavioral changelog/parity correspondence and scheduled-run evidence remain open. Maintainer contact is explicitly [owner-pending](owner-decisions.md). |
| F6 — Package identity | Partial | Approved names and future kernel home recorded; five registry404observations retained; independent spec/package version policy documented | Lookups do not reserve names. Registry/r-universe/Xeto reservations and optional npm scope remain unresolved; spec-version declarations must cover future packages. |
| F7 — Release engineering | Ordinary remote dry run verified; publication pending | [Actual six-language release](release-remote-dryrun-20261215/README.md) and [compact remote archive](release-compact-remote-20261215/README.md) independently verify 23 release files, installed native proofs and current checksum manifests; six package changelogs and the release checklist exist | Prepared publication jobs remain gated and unexecuted. Namespace reservations, publisher configuration, r-universe registration and same-commit public release acceptance remain pending; later catalog batches require new release evidence. |
| F8 — Working-group governance | Local path complete; outreach held | [Coordination and contribution](../governance.md) documents ACE-led collaboration, ordinary maintainer review, existing card states and variant disagreements; three source-oriented issue forms provide the external contribution path | No formal membership/voting or organizational representatives asserted. Upstream projects retain separate identities; maintainer outreach remains owner-held. |
| S0 — Spec scope and vocabulary | Acceptance verified locally | spec/README.md contains the scope, all stated non-goals and the single authoritative 15-term glossary; spec/VERSION is 0.2.0 | None for S0's stated local acceptance; later spec freezing is S8. |
| S1 — Rule card schema | Acceptance verified locally | JSON Schema 2020-12, reviewed FC01 example and notes, validator checks; conformance/tests/test_schemas.py rejects every required field with its name and invalid references | None for S1's stated local acceptance; later-family additions and spec 1.0 are not prerequisites to this example/schema gate. |
| S2 — Roles, units and bindings | Partial | 20 roles pass pinned-term checks. Old15 parsed role objects remain exact; new cooling command is pinned and four AIR station references are honest OBA extensions with null exact ontology/port aliases | Further-family bindings and upstream extension contributions remain pending. |
| S3 — Evaluation semantics | Partial; M1 acceptance preserved | Spec0.2 state binding and independent windows;44 classifier/25 stage fixtures and1005 rule cases pass their native checks | The numeric-text API ingress defect is corrected locally: explicit CSV parsing,5pre-authored typed cases,90independent focused checks,3586global passes and fresh installed-wheel tests; [evidence](typed-ingress.md). PR20 CI49263642946 passes and merged asd02dfed; public acceptance remains separate. Wider operators/families remain open. |
| S4 — Logic model | Partial | Staged contract merged PR11 `3f81d97`; dimensional helper merged PR13 `c37ddee` with CI49208951188 six passes/Rust skipped. Exact exponent algebra supports RSS typing, while all seven earlier analyses remain unchanged ([review](logic-dimensional-typing.md)) | Procedural-card acceptance and remaining operator coverage remain open; full catalog is tracked in C2–C8. Native predicates remain handwritten. |
| S5 — Golden vector format | Acceptance verified locally | 1005 readable cases across sixteen cards retain explicit tolerances and all seven kinds; required-field/null/fractional-duration schema rejection evidence | None for slice-format acceptance; source-oracle datasets remain S6. |
| S6 — Vector authoring and oracles | Partial |1005 literal cases and77 configured mutants killed;236 coil/command cases have independent pre-native reviews. FC13 now has a byte-reproduced LBNL observational illustration, separate from oracles | Additional matching-condition illustrations, unresolved bias-file identities and pinned upstream differential tooling remain open. |
| S7 — Conformance runner and matrix | Current112-card local reports verified; publication scoped separately | Seven current reports: Python/Rust2,880 cases each; PostgreSQL/R/Axon1,418 each; DuckDB/CDL1,005 each. Local matrix295verified/309unimplemented/68inexpressible; actual public110-card deployment has its own [acceptance](vpacc-public-20261215/README.md) | Wider-family runners and complete catalog acceptance remain open; unavailable capabilities stay visible. |
| S8 — Versioning and review states | Partial | Sixteen reviewed canonical cards retain scoped independent agent evidence; all six target columns are accepted for those profiles. Fifteen Source cards retain draft review state despite five verified runtime columns | Further-family review and specification 1.0 freeze remain open; runtime status does not imply overall card verification. |
| C0 — Source policy and source register | Partial | Public addenda, accepted pinned Open-FDD witness,12hashed LBNL sources and independent audit | No licensed-copy prerequisite imposed; remaining-family source claims/defaults/applicability still require witnesses. |
| C1 — Family and id scheme | Acceptance verified locally | spec/README.md defines stable lowercase dotted ids/families; generated rules/index.yaml matches cards and inventory targets; CI cards job runs its read-only check | None for C1. Meeting future family counts belongs to C2–C8, not the id/index scheme. |
| C2 — Guideline 36 multi-zone AHU fault conditions | Partial | All15 native conditions and1,005 canonical cases; reviewed15×14 page ledger, required controller/proof anchors and authored worked examples ([acceptance](canonical-page-acceptance/README.md)) | Matching-condition field illustrations and remaining publication gates retain their own scope; native/page breadth does not close M2. |
| C3 — Open-FDD catalog | Twenty-nine profiles implemented locally;60 remain | Fifteen AHU profiles pass413 cases on five targets; six Source screens pass159 and six economizer profiles pass355 on Python/Rust. Two draft RESET/TRIM cards add70 independently derived composite cases and native Python/Rust batch execution; [composed integration](reset-trim-composed-integration-20261215/README.md) | The actual shipping WASM passes unchanged worker, complete-table and100k budgets ([shipping acceptance](reset-trim-shipping-wasm-20261215/README.md)); CI and public acceptance remain open. Remaining60 rules, complete twin differential coverage and field qualification remain open. Canonical cards/vectors are unchanged. |
| C4 — NIST APAR | Python/Rust accepted; broader targets pending | 28 draft cards,351 independent cases and exact five-field cross-engine captures; current publicD1 acceptance and unchanged5ms worker/16.7ms chart budgets ([receipt](public87-acceptance/receipt.json)) | Four other targets and remaining family teaching/commissioning gates remain separate. Draft card status does not imply commissioned controls. |
| C5 — NIST VPACC | Native Python/Rust CI and current public runtime accepted; broader targets pending | Three draft cards, explicit batch APIs, complete rich diagnostics and interactive CUSUM workspaces;73 canonical rich histories plus12 independently derived supplements. All three exact-head workflows pass; [public acceptance](vpacc-public-20261215/README.md) verifies all85 histories on the actual110-card deployment | Other language kernels and remaining wider lesson/dataset gates remain open. The240-row FPU crop remains observational and supplies no VPACC verdict. |
| C6 — PNNL AIRCx | Python/Rust verified locally; publication pending | 17 draft cards,454 independent hand/RLE examples, explicit ten-field completed-window APIs,104-card metadata and273 verified cells; [current admission](aircx-final-admission/README.md) | SQL/R/Axon/CDL remain unavailable. First193-browser run retains189 passes/four corrected fixture failures;44 final focused checks and mounted1 pass. Public104 acceptance and final exact-head CI remain pending. |
| C7 — Guideline 36 single-zone AHU and fan-coil conditions | Metadata verified locally; runtime pending | Five draft fan-coil and fourteen draft single-zone cards, 470 literal hand condition fixtures, a separate clock refusal, 155 operational witnesses and 57 original diagrams; [current admission](unitary-current-admission/README.md) | All six native capabilities remain absent. The bounded supplied-grid, structural-binding and suppression policy is explicit; native assessment and full family acceptance remain open. |
| C8 — Legacy rules in this repo | Partial | Legacy algorithms preserved with baseline evidence | 17-rule reconciliation, SI cards/vectors and claim sourcing/removal not completed; legacy remains nonempty. |
| C9 — Generic and cross-referenced rules | Pending | Portal crosswalk generated as slice data only | Full family fault crosswalk/open-control-library map and added gap rules pending. |
| C10 — Fault relationships and alarm rollup content | Pending | Historical rollup docs/code preserved | Sourced causal lesson, relationship data and package decision absent. |
| C11 — Review workflow | Acceptance verified locally | Original review checklist, HTML/CSV/source-status tooling and descriptive tone audit;17controls, all15M2named/date/scope records,14lesson audits and standalone mobile/keyboard/axe checks | Records identify actual agent scope; no human signoff, status promotion or working-group governance is inferred. |
| W0 — Scaffold, build and deploy | Acceptance verified | Actual HTTPS acceptance covers sixteen rule pages/1005 cases at08d1adc and all first-five lessons atde1ab7b; deployment49227357466 succeeds | Later feature deployments retain their own checks. Superseded-portal archival is owner-pending. |
| W1 — Design system and shell | Owner-adjusted partial | Owner-approved original theme.scss, visual-system manifest, shell/deep links/themes/unit toggle and shared components; both-theme captures and current public pages inspected | All planned placeholder routes and complete accessibility acceptance remain to be audited; external ACE CSS was explicitly replaced by owner decision. |
| W2 — Content pipeline | Partial | scripts/build_content.py, enrich-content.mjs; web/src/data/generated | Schema-to-TS generation/read-only drift rejection now verified; full content reference-drift/safe notes/render audit remains. |
| W3 — Rule page | Acceptance verified for current public native pages | All fifteen G36 conditions plus flatline pass public49-UI/1005-worker checks at08d1adc. Current local70-browser suite passes, including three native R source/clipboard tabs | Other catalog pages, further dataset illustrations and later language publication retain separate gates. |
| W4 — Diagrams | Partial | Shared AHU/logic/timing views cover all fifteen conditions. The card-derived state view is public with exact topology/unknown-state caveats; current local70 checks retain qualified-reference and mobile keyboard coverage | Wider equipment schematics and complete later-family diagram acceptance remain open. Reference badges do not assert exact coil ports or automatic MAT/SAT fallback. |
| W5 — Lessons | Accepted | First-five phase public atde1ab7b; nine additional source-reviewed lessons merged PR26 after104browsers, with fourteen actual native demos and explicit transfer limits | Actual public acceptance at0306134 passes19checks; [independent closure review](w5-later-lessons/closure-review.md) verifies W5.1–3 and transfer limits. Broader family kernels remain separate. |
| W6 — Rule library and browse | Acceptance verified locally | Actual16-card searchable/faceted library, declared-column checklist, family guides and stable links;200syntheticmetadata filterbenchmark; seven generation tests/10Node/77browser+mounted1pass | Remote CI/public acceptance pending. Wider catalog breadth is owned by C3–C8; columnnames neverassertqualifiedbindings orassessment. |
| W7 — Playground | Current native cohorts accepted | Explicit local CSV/clock/equipment/role/SI mapping, worker captures and exact exports; 100,000 rows pass 20 distinct IDs (15 canonical and 5 Source) in CI. Actual public Source checks preserve microseconds/reserved labels and make no evaluation requests | Broader families and general cross-rule performance remain separate; current tests do not certify every future rule combination. |
| W8 — Conformance page | Verified locally for current112 metadata; current110 public evidence separate | Seven current normal reports yield295verified/309unimplemented/68inexpressible cells. [Public110 acceptance](vpacc-public-20261215/README.md) pins actual deployed source/assets | RESET/TRIM and later catalog publication remain separate; no public112 claim follows from the local matrix. |
| W9 — Glossary and quiz | Quiz deferred by owner | 15 typed authoritative terms and first-use links remain available. The previously reviewed28-question static bank remains an unused draft artifact | Learner quiz, results, receiver and learning analytics are outside active scope. Preserve historical113-browser/mounted evidence without claiming a learner-facing quiz. |
| W10 — Agent-facing files | Acceptance verified locally | Stable canonical cardbytes, rules/vectorcatalogs, taskindex/capabilities/guide, source/role/spec/schema/provenance, sitemap/robots/manifest;59assets and mounted-base links verified againstfresh64-cellmatrix | Remote CI/public acceptance pending; no upload/remote evaluation capability claimed. |
| W11 — Accessibility, performance and browser tests | Current scope verified; wider audit open | Main unchanged rerun: 124 browsers plus mounted check pass; fixed 2,000-sample worker p95 0.4ms, constant/alternating charts 3.9/2.6ms under unchanged 5/16.7ms budgets. Twelve published Source/glossary checks and canonical 1,005-case worker replay pass | Original 18.5ms excursion remains retained without a claimed cause. Fixed cohorts do not certify every rule; wider accessibility/browser acceptance remains open. |
| PY0 — Package skeleton and core | Acceptance verified | All named core modules including status.py, Pydantic cards.py, packaged-card wheel hook and public API exist; numeric-stage/vector tests, Ruff and pyrefly pass; isolated installed-wheel API receipt | Current slice/package acceptance is proven; future operators and rule families retain their own work packages. |
| PY1 — Slice rules and conformance runner | Acceptance verified | Three native predicates and actual CLI; named parametrized71-case Level2suite; Python capability/negative claim regressions; Linux CI/deploy passed | No additional prerequisite for this slice package; all15G36conditions remain PY2. |
| PY2 — G36 AHU set | Acceptance verified locally | All fifteen conditions plus separate operating-state utility/tests implemented; current matrix verifies each Python cell. Fresh sdist-built external wheel passes1005 both CSV loaders, full-output parity and sixteen exact descriptions/raw card bytes | No remaining own-package native gate; C2/M2 illustrations/lessons, remote publication and later families remain separately open. |
| PY3 — Open-FDD family and differential test | Partial | Fifteen native AHU Source profiles pass413 pinned PostgreSQL-oracle cases and actual captured execution; public Python runner passes1,418 | Remaining74 Source rules, full83-twin differential coverage and six SQL-only analytics remain open. |
| PY4 — Compatibility interface and legacy migration | Partial | Legacy namespace shim/historical variants | Card-generated compat module and migration/retirement of all legacy rules absent. |
| PY5 — Remaining families | Partial | Native APAR28, AIRCx17 and VPACC3 execution is covered by source-derived fixtures and installed consumers; dedicated batch APIs preserve family semantics | Single-zone/fan-coil and original SI implementations, broader cross-language coverage and final inventory audit remain pending. VPACC remote/public acceptance is separate. |
| RS0 — Reuse decision and crate layout | Acceptance verified | Owner-approved reuse decision and sibling semantics comparison; native columnar model without Polars; native/WASM builds passed in Linux CI/deploy | Later sibling integration/publication is explicitly deferred by the recorded owner decision. |
| RS1 — Kernel and slice rules | Acceptance verified | Rule trait, State::step batch fold, three native predicates and build-time embedded cards;71Level2batch/streaming cases,16Rust tests and clippy pass in Linux CI/deploy | Wider G36/family kernels remain RS3/RS4 rather than prerequisites for slice acceptance. |
| RS2 — WASM binding and worker contract | Acceptance verified | Pinned WASM build, typed input/output worker API, ts-rs/check and runtime contract; actual public71vectors and2000-sample workerp950.40ms; compressed WASM budget recorded | Acceptance covers current native slice; future kernels require their own conformance and performance evidence. |
| RS3 — G36 AHU set | Acceptance verified locally | All fifteen conditions pass native/compiled-WASM vectors;1005 canonical cases and51 Rust tests, including batch/streaming audit coverage; current matrix verifies each Rust cell | No remaining own-package native gate; current remote acceptance and broader content/milestone scope remain separate. |
| RS4 — CLI, streaming API and remaining families | Partial | oba-cli implemented for shared vectors | General CLI, streaming API and remaining families pending. |
| SQL0 — Dialect, input contract and harness | Acceptance verified | SQL input/params/output contract, shared fragments, portability gate and native harness;22fragment checks agree on DuckDB/PostgreSQL, with actual Linux PostgreSQL service CI/deploy | Evidence is for the current portable fragments and declared engine versions; future SQL features require the same gate. |
| SQL1 — Slice rules | Acceptance verified | Three native series/summary queries pass all71Level2cases on bothDuckDB andPostgreSQL; fresh reports verified in actual Linux CI/deploy | All15G36queries and state view remain SQL2; absent families are not slice-package blockers. |
| SQL2 — G36 AHU set | Acceptance verified locally | All fifteen handwritten queries pass1005 cases on DuckDB/PostgreSQL; shared native operating-state views and44 classifier cases exist. New236 cases have exact Python diagnostic/full-timeline parity | No remaining own-package native gate; remote publication and later-family portability gates remain separate. |
| SQL3 — Open-FDD family alignment | Pending | Upstream lock only | 89-rule teaching SQL/oracle differential and complete difference ledger absent. |
| SQL4 — Remaining families | Pending | No completed family artifacts | Native remaining family queries and portable VPACC stateful formulation pending. |
| R0 — Package skeleton and core | Acceptance verified | Native data.table/R core, UTC data-frame API, roxygen package/docs, packaged card/source drift,156 assertions and clean current4.6.2/previous4.5.3 checks; final namespace/lexical-environment guard and8negative/2positive CLI cases | PR19 finalhead4a7407c CI49258830949 passes all9jobs, including both R versions; mergedec01d4c. Owner-confirmed Andrew Rodgers maintainer metadata passes both installed R versions; distribution remains in R3/F7. |
| R1 — Slice rules and conformance runner | Acceptance verified locally | Handwritten FC01/FC04/flatline retain71 Level2 cases inside the fresh1005-case R report; exact Python full-output/diagnostic/timeline parity on both runtimes and six original source files unchanged | PR19 CI49258830949 passes; public source/matrix acceptance remains separate. |
| R2 — G36 AHU set | Acceptance verified locally | All fifteen conditions plus flatline are admitted; both pinned R versions pass1005 rule cases,44 classifier cases,25 stage fixtures and exact full Python diagnostics/timeline parity; independent review CLEAR | PR19 CI49258830949 passes; public source/matrix acceptance remains separate. Later families and distribution are R3. |
| R3 — Remaining families and distribution | Pending | Clean full-G36 package checks exist, without publication | Maintainer metadata is confirmed and checked; remaining families, LBNL vignette and r-universe installability remain open. |
| AX0 — Runtime, harness and container | Acceptance verified in CI | Pinned Haxall4.0.7/Java container, actual image witness, compiled-library harness, canonical units and32 core contracts; [integration](axon/integration.md) | PR22 actual AMD64 CI49273306698 succeeds; later runtime cache hits remain revision-scoped. |
| AX1 — Lib structure and core functions | Acceptance verified locally | aceiot.oba compiled Xeto library, handwritten folds, drift-checked card metadata;44 classifier/25 stage fixtures and28 typed/alias contracts pass | Public incremental API and finer-than-millisecond timestamps are outside this bounded batch profile. |
| AX2 — Slice rules and G36 AHU set | Acceptance verified locally | All16 native Axon rules pass1,005 canonical cases and complete Python parity on Haxall; executable use-guide checks pass | PR22/main all ten CI jobs succeed; actual public027dc699 acceptance verifies16 source copies/80 cells/1,005 worker cases. Later families remain AX5. |
| AX3 — Fantom pod | Packaging and remote workflow accepted | PR35 preserves all 185 bodies, typed canonical 1,005 cases, full Python parity, nine guards and 73 existing Axon tests. Exact-head Fantom workflow 49372541989 passes; [receipt](axon-fantom-current/acceptance.json) | Annual stage evidence supports no new numerical kernel. Distribution/publication remain F7; Source profiles retain their separate API. |
| AX4 — Coldxall conformance | Pending | No second Axon runtime evidence | Coldxall harness/results/issues and owner public-naming decision absent. |
| AX5 — Remaining families | Partial | Fifteen native Source profiles and185 merged functions pass1,418 cases; strict413 Source captures and1,005 canonical full traces | Remaining74 Open-FDD profiles and APAR/VPACC/AIRCx remain open; publication is separate. |
| CDL0 — Scope, reuse and expressibility rules | Partial; owner-held contact | Pinned prior-art and full Buildings content audit, explicit connectors/clock bounds, locked published0.2 crates and16card expressibility decisions; [integration](cdl/root-integration.md) | Maintainer contact remains owner-held; local scope acceptance is evidenced. |
| CDL1 — Hand-built slice rules as CXF | Acceptance verified locally | Original three standard-block semantic/execution pairs preserved byte exact; five literal hand cases pass, all six graphs validate with published CLI | Remote CI/publication remain separate. |
| CDL2 — Generator from the logic tree | Acceptance verified | Native Rust typed-card generator/operator mapping,16 default profiles,1,005 cases and exact full traces; published editor imports all16/5,509 nodes with zero overlaps and contained36px glyphs | [Production receipt](cdl-editor-layout/public/host-production/acceptance.md); later-family expressibility remains CDL5. |
| CDL3 — Verification by execution | Acceptance verified locally | Actual locked cdl-exec graphs pass1005cases; complete trace/summary/diagnostics parity, bounded refusal controls and fresh96-cell matrix | Remote CI/public CDL acceptance remain separate. |
| CDL4 — Modelica output and Buildings library check | Acceptance verified on Linux | PR29/1dc28c6;16complete actual Linux roundtrips retain structure/values/units/bounds/exact final sets;6parser and10CLI controls; normal and external CI pass | Bare published extractor loss stays explicit; bounded adapter is required. No Modelica numerical simulation is claimed. |
| CDL5 — Remaining expressible rules | Pending | No CDL wider catalog | All expressible remaining families and public inexpressible list absent. |

## Accepted M1 milestone

The [deployment/public receipt](m1-live-acceptance.md) and
[machine-readable public check](m1-live-acceptance-20253be.json) identify deployed commit
`20253be61100e20afaf641cf15a630e8cb5e2b68` and successful
[deploy run49146551052](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49146551052).
Linux CI/deploy passed298pytest tests/one preserved skip,16Rust tests, all71cases in four
native reports and15browser tests. Actual public checks reproduced71worker outputs across
three pages, confirmed nine native matrix cells, exact downloads, license access and no errors.
The public worker's25timed2000-sample calls measuredp950.40ms; public chart checks measured
p952.30ms for both patterns and passed shifted-event cache invalidation and oversized gaps.
These close M1's deployment/worker/frame-budget uncertainty, not the later catalog or releases.
The status.py module and Pydantic card loader now exist; their former missing-artifact audit
claims are withdrawn after inspection. Core stage tests and packaged-wheel evidence support PY0.

## Evidence for locally accepted packages

These package judgments use their own plan wording, not the completion requirements of a
later workstream. They do not establish M1 deployment, the complete rule catalog or M6 release.

- **F0/F1:** Git history records the baseline squash PR1 as `cd1920f`, the byte-preserving
  layout PR2 as `22e2272`, and the implementation squash PR3 as `7619ed1`. PR2 moved the old
  namespace without source edits; PR3 completed the canonical `legacy/` location and compatibility
  aliases. The [baseline audit](foundation-baseline.md) records92passing tests/1skip before moves,
  the same result immediately after moves, and98passing legacy tests/1skip after compatibility
  checks. The four supposed duplicates differed, so they were relocated to `historical/` with
  aliases rather than deleted as equivalent code. Both test trees were consolidated and all five
  draft reports preserved with the requested header; only README/AGENTS/CLAUDE markdown remains
  at the root. The [isolated receipt](pr3-clean-checkout-and-package.md) targets committed9117aee:
  locked sync and286passing tests/1skip leave status clean, with no tracked bytecode/tool state.
  [Seven PR3 CI jobs](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49134589031)
  additionally exercise the clean Linux toolchain; these observations do not certify future commits.
- **F3:** The [licensing audit](licensing-audit.md), [source policy](../content-source-policy.md)
  and [notices](../THIRD_PARTY_NOTICES.md) identify actual imports, permitted use and retained
  terms, including ontology and locked dependency notices. Unused sources are explicitly identified
  rather than represented as imports; GPL code was not imported. The original stylesheet avoids an
  assumed ACE licence. The [package receipt](pr3-clean-checkout-and-package.md) records the initial
  missing-license defect and its fix: direct wheel and wheel rebuilt from the sdist have identical
  bytes, bundled cards and `.dist-info/licenses/` LICENSE/NOTICE, with installed APIs working outside
  every checkout. Browser notices are also shipped and publicly reachable. Later release-specific
  archives remain F7 work, not a reason to disregard verified current-source attribution.
- **F4:** The [guide audit](contributor-guide-audit.md) identifies the actual registration and
  content-generation steps. The subsequent [isolated walkthrough](f4-contributor-walkthrough.md)
  adds one hypothetical Python-only rule with independent vectors, completes package/content/
  browser gates and demonstrates truthful language gaps. Its discovered browser capability
  selector correction and regression are included in the follow-up worktree; no experimental
  catalog rule is published. AGENTS.md and CLAUDE.md remain identical and the PR checklist covers
  the full rule-page definition of done.
- **S0:** [spec/README.md](../../spec/README.md) contains the requested scope and non-goals and
  defines rule, family, variant, role, binding, parameter, gate, holdoff, confirmation, raw fault,
  confirmed fault, coverage, status, vector and conformance level in its vocabulary table.
  It is the authoritative glossary; the other spec documents elaborate operational behavior.
  [VERSION](../../spec/VERSION) remains 0.1.0 as requested.
- **S1:** [The schema](../../spec/rule-card.schema.json) declares JSON Schema 2020-12 and the card
  groups named in S1. Long-form teaching material is in each rule's notes. FC01 has an independent
  catalog-agent review recorded in its card. The current card validator succeeds.
  [Schema tests](../../conformance/tests/test_schemas.py) parameterize every actual root required
  field and require a rejection message naming it; temporary-corpus tests reject unresolved logic,
  role, pipeline and math-symbol references. The schema/contract acceptance suite passed 73 tests.
  Later-family feedback is normal maintenance; the 1.0 freeze belongs to S8, not S1's acceptance.
- **S3:** [Semantics](../../spec/semantics.md) explicitly covers input errors, missing evidence,
  elapsed intervals/gaps, ordered stages, outputs/status, numerics, the streaming fold and known
  alternatives, with numeric examples. Ambiguities found during implementation—missing-input
  holdoff, all-served-group mode history, bounded commissioning and sparse control events—are
  resolved there. Python and Rust were implemented by different agents under the requested
  multi-agent workflow; their native runners pass the same 71 independently derived vectors.
  The Rust CLI additionally compares batch and streaming output for every case. These prove the
  stated M1 slice acceptance, not the later-family kernels.
- **S5:** [Vectors](../../spec/vectors.md) and both vector schemas define the CSV/case/expected
  layout, Level 1/Level 2 comparison and exact-series/declared-duration tolerance rules. Each of
  the three slice rules has healthy, fault, boundary, missing, gap, gate_off and irregular cases.
  Current counts are 34 FC01, 26 FC04 and 11 flatline cases; the largest input has 122 rows.
  Case metadata contains readable hand arithmetic and expected values are directly inspectable.
  Schema tests accept boolean/null series and fractional seconds and reject wrong types, missing
  fields and negative durations. Oracle tooling and measured datasets are separate S6 tasks.
- **C1:** [The family/id scheme](../../spec/README.md) and [generated index](../../rules/index.yaml)
  distinguish stable ids, authored cards and planned source-family totals.
  `scripts/build_rule_index.py --check` succeeds and is called by `make cards` in CI. Its generator
  rejects an unknown family or an id without its family prefix. C1 asks for this scheme and index
  consistency, not delivery of the later catalog's planned number of rules.

S4 remains partial because fifteen G36 expressions and a procedural catalog card are not yet
present. S6 retains its upstream oracle/parity and attributed LBNL dataset tasks. S7 retains the
unimplemented R/Axon/CDL runners and full nightly scope. S8 retains the six-language G36/spec 1.0
freeze. The overall goal remains incomplete.

F2's [observed CI/deployment receipt](m1-live-acceptance.md) links the seven passing PR3 jobs and
[first Pages deployment](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49135177064).
It supersedes the earlier baseline audit's historical statement that all remote execution was
unverified. It does not demonstrate F2's exact selective-failure injection or accept M1: PR4/main CI passed, but deployment caught a worker-budget failure.
F5's [sync receipt](openfdd-sync-verification.md) records immutable commit/tag identities,
byte-reproduction, non-execution/stale-output/default-change tests and the historical drift report.
The monthly workflow is implemented; its remote schedule and issue creation remain unobserved.
The receipt explicitly limits changelog comparison to registry/math/role changes, while
[upstream findings](../upstream-findings.md) honestly records that no upstream issues were filed.

## Requirement checklist

Every numbered checkbox below preserves one explicit workplan task. A checked item has evidence for that complete task; unchecked items are partial, pending or unproven. Individual checked tasks do not establish package acceptance; the table above records remaining package scope. The authoritative acceptance paragraphs, dependencies, milestones and risks remain in the linked plans. No task is removed because its milestone is later.

Plans: [foundation](../plans/00-foundation.md), [spec](../plans/01-rule-spec-and-conformance.md), [catalog](../plans/02-rule-catalog.md), [portal](../plans/03-learning-portal.md), [Python/Rust/SQL](../plans/04-python-rust-sql.md), [R/Axon/CDL](../plans/05-r-axon-cdl.md).

- [x] **F0.1** Decide the fate of `air-and-water`: open a PR to `main` and squash-merge it as the legacy baseline, so later moves have history to point at.
- [x] **F0.2** Add `.gitignore` (Python, Node, Rust `target/`, R, `.venv`, `.DS_Store`, `.claude-flow/`, `.hive-mind/`, `sources-licensed/`).
- [x] **F0.3** Remove tracked `__pycache__` directories with `git rm -r --cached`.
- [x] **F0.4** Delete the four flat duplicates (`rules/ahu_leaking_cooling_valve.py`, `rules/ahu_sensor_bias.py`, `rules/ahu_stuck_oa_damper.py`, `rules/vav_leaking_reheat_valve.py`) after confirming the nested modules cover them; record any behavioural difference in the PR. **Resolved after comparison:** all four differ; preserve them as historical variants with compatibility aliases rather than delete distinct algorithms (baseline audit above).
- [x] **F0.5** Merge the two test trees into one; delete `src/open_building_analytics_wg/tests/`.
- [x] **F0.6** Move the five untracked root markdown documents to `docs/legacy/` unchanged and commit them, with a header line on each: "Unreviewed draft. Figures and claims are not yet sourced. See docs/plans/02-rule-catalog.md C8 and C10."
- [x] **F0.7** Run the existing 62 tests and record the result in the PR. **Observed baseline:**92pass/1skip; the62-test estimate was stale.
- [x] **F1.1** Create `spec/`, `rules/`, `packages/{python,rust,sql,r,axon,cdl}/`, `conformance/`, `web/`, each with a short README stating its purpose and owner workstream.
- [x] **F1.2** Move `src/open_building_analytics_wg/` to `packages/python/src/open_building_analytics/legacy/` and `tests/` to `packages/python/tests/legacy/`, as a move-only PR. Keep imports working. **Staged evidence:** PR2 preserves bytes under the old namespace; merged PR3 completes canonical legacy relocation/import aliases.
- [x] **F1.3** Root `pyproject.toml` becomes a uv workspace; `packages/python/pyproject.toml` owns the package. Python 3.13 in `.python-version`.
- [x] **F1.4** Root `Cargo.toml` workspace pointing at `packages/rust/crates/*`, edition 2021, MSRV 1.85 to match `../ace-s223-explorer`.
- [x] **F1.5** Root `justfile` (or `Makefile`) with one entry point per gate: `lint`, `test`, `conformance`, `web`, each delegating to the language tool.
- [x] **F1.6** Rewrite the root README: what the project is now, link to the portal, the six packages, how to contribute a rule. Move the interface straw-man text to `docs/legacy/interface-v0.md`.
- [x] **F2.1** `.pre-commit-config.yaml`: ruff (lint and format, `--fix --exit-non-zero-on-fix`), pyrefly (blocking), trailing-whitespace, end-of-file-fixer, check-yaml, check-toml.
- [x] **F2.2** `[tool.ruff]` line length 100; `[tool.pyrefly]` configuration.
- [ ] **F2.3** `.github/workflows/ci.yml` on pull requests with path-filtered jobs: `python`, `rust` (fmt, clippy with warnings denied, test, `wasm32-unknown-unknown` build), `sql`, `r`, `axon`, `cdl`, `web` (type check, unit tests, build), `cards` (schema validation of every card), `conformance` (S7).
- [x] **F2.4** `scripts/check_file_length.py` enforcing the 500-line limit on authored files, with an allowlist for generated files and vectors.
- [x] **F2.5** `scripts/check_links.py` for relative links in `docs/`, `spec/` and `rules/`.
- [x] **F2.6** `.github/workflows/deploy.yml` on push to `deploy`: full gate, build the portal, publish to GitHub Pages (W0 owns the build step).
- [x] **F3.1** Add `LICENSE` (recommend MIT for code, matching Open-FDD and the sibling explorers) and state the licence for prose and figures (recommend CC BY 4.0). **Owner** confirms.
- [x] **F3.2** `THIRD_PARTY_NOTICES.md` in `docs/` and a `licenses/` folder: Open-FDD (MIT), LBNL FDD datasets (CC BY 4.0, DOI 10.25984/1881324), VOLTTRON applications (Apache-2.0 and BSD-3), Modelica Buildings Library and `cdl-*` crates, open-control-library (Apache-2.0) if any card or vector derives from it.
- [x] **F3.3** Record per-source licence and permitted use in `docs/content-source-policy.md` (C0).
- [x] **F3.4** Do not import GPL code. The SkySpark APAR Axon repository (`mattgwwalker/...`, GPL-3.0) may be read as a reference for results only; no code is copied into `packages/axon/`.
- [x] **F4.1** Replace the untracked `CLAUDE.md` (which describes the old stub) with an `AGENTS.md` and an identical `CLAUDE.md`, following `../bacnet-network-calculator/AGENTS.md`: toolchain table, layout tree, daily commands, conventions, the rules from the roadmap.
- [x] **F4.2** `docs/contributing-a-rule.md`: the path from idea to merged rule (card, sources, vectors, implementations, page review). Written after the M1 slice so it reflects what worked.
- [x] **F4.3** PR template with the rule-page definition of done from 02 as a checklist.
- [x] **F5.1** `spec/upstream/openfdd.lock.json`: repository URL, commit, release tag, date, and sha256 of `sql/fdd/registry.yaml`, `roles/openfdd-roles.json`, `open_fdd/notebook/rule_math_{a,b,c}.py`, `tests/parity/baseline.json`. Initial pin: `16b34032`, release 5.1.0, PyPI 4.6.0.
- [x] **F5.2** `scripts/sync_openfdd.py`: clone the pinned commit into a temporary directory (no code from it is executed), read the registry, roles and math tables, and emit `rules/openfdd/_generated/` draft data used by C3. A `--check` mode fails when generated data is stale.
- [x] **F5.3** `scripts/sync_openfdd.py --diff <new-commit>`: report added, removed and changed rules, parameters, defaults and roles as `docs/evidence/openfdd-drift-<date>.md`.
- [x] **F5.4** Scheduled workflow (monthly) that runs the diff against upstream `master` and opens an issue. **Implemented; scheduled execution/remote issue creation unobserved.**
- [ ] **F5.5** `docs/upstream-findings.md`: differences and errors we find, each with a link to the upstream issue we filed.
- [ ] **F6.1** Check availability and reserve: PyPI `open-building-analytics`; crates.io `oba-rules`, `oba-wasm`, `oba-cli`; r-universe organisation and R package name (R names allow letters, digits and dots only; recommend `openbuildinganalytics`); Xeto lib name (recommend `aceiot.oba`); npm scope if the WASM package is published.
- [ ] **F6.2** One version policy: spec version (`spec/VERSION`) is independent; each package has its own semantic version and declares the spec version it implements.
- [x] **F6.3** Record the outcome in `docs/package-identity.md`.
- [ ] **F7.1 — Ordinary dry run verified; publication pending.** Concrete workflows assemble and verify all six distributions; actual remote runs49631809092 and49650090663 pass. Prepared PyPI/crates.io/r-universe/GitHub release jobs remain gated and skipped; no registry settings or publication changed.
- [ ] **F7.2 — Dry-run attachment verified; publication pending.** All 23 release files include exact `conformance.json`, checksum manifest and native receipts at the recorded source state. No public package release is claimed.
- [x] **F7.3** All six package `CHANGELOG.md` files and `spec/CHANGELOG.md` exist and are included in release validation.
- [x] **F7.4** [Release checklist](../release-checklist.md) records quality, matrix, upstream lock, notices, installed-package evidence and same-commit portal acceptance. Its future publication prerequisites remain explicit and unfulfilled.
- [x] **F8.1** Local [coordination and contribution](../governance.md) documents ordinary maintainer approval, existing `draft`/`reviewed`/`verified` states and source-qualified variants. Integration review/publication remain separate; no formal charter is asserted.
- [x] **F8.2** Three GitHub issue forms collect rule proposals, source errors and native conformance differences with reproducible evidence.
- [x] **F8.3** Governance documents independent upstream identities, local issue reporting and proposals for shared vectors/cross-links. External maintainer outreach remains owner-held.
- [x] **S0.1** `spec/README.md`: scope (rule definition, inputs, evaluation, outputs, vectors), non-goals (data transport, storage, scheduling, alarm routing, root-cause ranking), and a glossary: rule, family, variant, role, binding, parameter, gate, holdoff, confirmation, raw fault, confirmed fault, coverage, status, vector, conformance level.
- [x] **S0.2** `spec/VERSION` starting at `0.1.0`.
- [x] **S1.1** Write the schema; keep teaching prose in the card short and move long-form text to `rules/<family>/<id>/notes.md`.
- [x] **S1.2** `scripts/validate_cards.py` (schema validation, id uniqueness, source ids resolve, every parameter used in `logic` is declared, every role exists in S2).
- [x] **S1.3** Example card for `g36.mzvav.fc01`, reviewed by the catalog workstream before the schema is called v0.
- [x] **S2.1** Vendor upstream `roles/openfdd-roles.json` and its schema at the pinned commit into `spec/roles/upstream/` (unchanged, with sha256 in the lock file from F5).
- [ ] **S2.2** `spec/roles/oba-roles.json`: our view over it. For each role: name, quantity kind, canonical SI unit (QUDT identifier), value type, the upstream 223 basis, the Haystack binding, and a Brick class binding that we add (upstream has none; start from the old `open_fdd_to_schemas.csv` mapping in the stale fork and verify each class against a pinned Brick release).
- [ ] **S2.3** Extension process: roles needed by non-Open-FDD families (for example energy recovery temperatures for a restored FC16, VPACC's airflow setpoint) are added under an `oba:` grounding with the same fields, and offered upstream.
- [ ] **S2.4** `spec/units.md`: canonical units; temperature differences in kelvin; positions, speeds and commands as percent 0–100; statuses as 0/1; the display-conversion table the portal uses. Implementations never convert units inside a rule.
- [ ] **S2.5** `scripts/validate_roles.py`: unit identifiers exist, Brick and Haystack terms resolve against pinned ontology files in `spec/ontologies/`.
- [x] **S3.1** **Input model.** One equipment at a time; rows of `timestamp_utc` plus one column per role; strictly increasing timestamps (define handling of duplicates and out-of-order rows as input errors, not silent fixes).
- [x] **S3.2** **Missing data.** A null input makes the raw result unknown for that sample unless the rule card states otherwise. Unknown is never counted as fault or as pass.
- [x] **S3.3** **Elapsed time.** Each sample holds forward to the next sample. A gap longer than `maxGapSeconds` (default 3600) contributes no covered time and breaks any persistence streak. The last sample has no forward interval.
- [x] **S3.4** **Stages**, each optional and selected per card: `runProof` (equipment proven on by status, else command, above 0.05), `holdoff` (ignore a period after start or mode change), `smoothing` (none, or a trailing time-window mean; needed for G36 averaged values), `predicate` (the rule's raw fault test), `confirmation` (raw fault must hold for an elapsed duration; define whether the whole streak or only the part after confirmation counts, and state it), `coverageFloor` (minimum active coverage before any fault time is reported).
- [x] **S3.5** **Outputs.** Series: `raw` and `confirmed`, each true, false or null. Summary: `status` (`fault`, `pass`, `not_assessed` with a reason code, `not_applicable`), `faultSeconds`, `coveredSeconds`, `activeSeconds`.
- [x] **S3.6** **Numerics.** IEEE double; comparisons are exactly those written in the card (strict or non-strict); NaN and infinities are treated as missing.
- [x] **S3.7** **Batch and streaming.** Define the streaming form as a fold over samples with explicit state, and state that batch and streaming must agree on every vector. This is what lets CDL and Axon streaming implementations be tested against the same cases.
- [x] **S3.8** **Known alternatives.** Document where Open-FDD (instantaneous values, clock-hour counting), G36 (averaged values, alarm delay) and APAR (mode selection, exponentially weighted averages) differ, so that cards choose stages deliberately.
- [ ] **S4.1** `spec/logic.md` and `spec/logic.schema.json`: a small typed expression tree. Leaves are roles, parameters and constants. Operators: arithmetic, `abs`, `min`, `max`, `sqrt`, comparisons, `and`, `or`, `not`, and `isNull`.
- [ ] **S4.2** Named stateful operators with defined semantics in S3: `countTransitions(window)`, `rollingRange(window)`, `rollingMean(window)`, `rollingStd(window)`, `delta`, `rateOfChange`, `cusum(k, h)`, `startsPerWindow(window)`, `heldFor(duration)`.
- [ ] **S4.3** Rules that do not fit (quantile baselines such as Open-FDD FILTER-LOAD, monthly utility comparisons) set `logic.kind: procedural`, give the algorithm in numbered prose, and are excluded from generated diagrams and from CDL.
- [ ] **S4.4** `scripts/logic_tools.py`: type-check a logic tree against the card's roles and parameters; render it to LaTeX and compare with the hand-written `math.latex` (report, not block); render it to a graph description consumed by the portal's logic diagram (W4).
- [ ] **S4.5** Implementations in each language are hand-written and idiomatic (D6). The logic tree is the reference for reviewers and tools, not a code generator for the six packages. The exception is CDL, where generation from the tree is the plan (CDL2).
- [x] **S5.1** Write the schemas `spec/vector-case.schema.json` and `spec/vector-expected.schema.json`.
- [x] **S5.2** Define two conformance levels: **Level 1** compares summaries (required of every language); **Level 2** compares per-sample series (required where the language returns a series; SQL may be Level 1 only for a rule if a per-sample form is impractical, with the reason recorded).
- [x] **S5.3** Define tolerances: series compare exactly; durations compare within one sample interval or an absolute tolerance stated in the case.
- [x] **S5.4** Keep vectors small (tens to hundreds of rows) and human-readable; larger datasets go in `conformance/datasets/` and are referenced, not copied per rule.
- [ ] **S6.1** Evidence policy in `spec/vectors.md`: a vector's `basis` is one of `hand-derived` (the arithmetic is shown in `case.json` or `notes.md`), `source-example` (a worked example in a cited public document), or `oracle` (an independent implementation at a pinned version, named). Vectors whose expected values were produced by our own implementation are marked `regression` and do not count toward conformance status.
- [ ] **S6.2** `scripts/vectors/from_openfdd.py`: generate cases for `openfdd.*` cards by running the pinned upstream pandas package as an oracle on inputs we author. Upstream is a development-only dependency installed in an isolated environment.
- [ ] **S6.3** `scripts/vectors/from_parity_dataset.py`: reuse upstream's deterministic generator (`open_fdd/parity/dataset.py`, profiles `basic`, `inject`, `edge`) to build the larger `conformance/datasets/openfdd-parity/` set with upstream's pinned verdicts as expected summaries.
- [ ] **S6.4** `conformance/datasets/lbnl/`: a small curated extract of the LBNL FDD datasets (CC BY 4.0) converted to SI and role names, with a script that reproduces it from the published files and the attribution text. Used for worked examples and for false-positive checks on fault-free data, not as ground truth for rule equations.
- [ ] **S6.5** Mutation check `scripts/vectors/mutants.py`: for each rule, apply small mutations to the reference implementation (flip a comparison, drop a tolerance term, swap min and max) and require that at least one vector fails for each. A surviving mutant means a missing vector.
- [ ] **S6.6** Hand-authored boundary cases reviewed by a second person.
- [ ] **S7.1** `conformance/README.md`: the runner contract. Each language package provides a command that takes `--rules <glob>` and `--out results.json`, discovers vectors under `rules/`, runs them and writes results in `conformance/results.schema.json` (rule id, case id, level, pass or fail, difference detail, implementation version, runtime version).
- [ ] **S7.2** `conformance/build_matrix.py`: merge the six result files with card metadata into `web/public/conformance.json` (rule by language: `verified`, `failing`, `not implemented`, `not expressible` with reason) and a markdown summary for PR comments.
- [ ] **S7.3** CI job `conformance` runs the runners for languages touched by the PR and all of them nightly.
- [ ] **S7.4** A rule's language cell is `verified` only when all non-regression vectors pass at the required level.
- [ ] **S8.1** Card `revision` increments on any change to logic, parameters, defaults or vectors; ids are never reused.
- [ ] **S8.2** Card `status`: `draft` (generated or first written), `reviewed` (content checked against sources by a second person), `verified` (reviewed, and at least two languages pass conformance). The portal shows the status on every rule page.
- [ ] **S8.3** Spec changes follow semantic versioning; `spec/CHANGELOG.md` records them; a breaking change requires regenerating the matrix.
- [ ] **S8.4** Spec 1.0 is frozen at M6, after all six languages have implemented the G36 set.
- [ ] **C0.1** `docs/content-source-policy.md`, modelled on `../ace-s223-explorer/docs/content-source-policy.md` and `../ace-hmi-primer/docs/content-maintenance.md`: original prose only; no reproduced tables or clause text from ASHRAE documents; short marked quotations with a locator only where needed; basis labels (`published-standard`, `public-addendum`, `government-report`, `open-source-code`, `engineering-practice`, `oba-original`); licensed PDFs kept in a gitignored `sources-licensed/`.
- [ ] **C0.2** `spec/sources.json`: id, citation, URL, licence, access date, sha256 of the pinned file for free documents. Initial entries: NISTIR 6964, 6994 and 7365; PNNL-27338 and PNNL-19104; the public G36 addenda (u to 2018; p to 2021; e, h and k to 2024); Open-FDD at the pinned commit; LBNL FDD datasets and the Scientific Data paper; Title 24 JA6.3; the OBC CDL specification; VOLTTRON economizer and airside applications; open-control-library.
- [ ] **C0.3** Resolve the unverified items from the roadmap: G36 section numbers for each equipment type, the operating-state applicability of each fault condition, and the published default values, using a licensed copy of Guideline 36-2024 (owner decision 8) or, failing that, only what the public addenda state. Record the result in `docs/evidence/g36-traceability.md`.
- [ ] **C0.4** `scripts/check_sources.py`: every card source id resolves; pinned hashes match; links respond.
- [x] **C1.1** Write the scheme into `spec/README.md`; ids are lower case, dot separated, stable.
- [x] **C1.2** `rules/index.yaml` generated from cards; `rule-inventory.md` is checked against it in CI once cards exist.
- [ ] **C2.1** Shared lesson material (also used by W5): the AHU schematic and its sensors; the operating states and how they are determined; why each equation carries sensor-error and fan-heat terms (error propagation, including the root-sum-square form); averaging and alarm delay.
- [ ] **C2.2** One card and notes file per fault condition under `rules/g36.mzvav/fc01` … `fc15`. Parameters use the guideline's published SI defaults with `defaultSource` set; the card states where Open-FDD's defaults differ and links the `openfdd.*` variant.
- [ ] **C2.3** Math: write LaTeX from the logic tree and check it against upstream's `rule_math_a.py` entries. Do not copy the old `latex_generator.py` strings from the stale fork; they contain sign and min/max errors (FC2, FC3, FC13).
- [ ] **C2.4** Decide and document, per fault condition, the evaluation stages (S3): averaged inputs, the operating-state gate, mode-change suppression and alarm delay.
- [ ] **C2.5** Figures: one base AHU schematic with per-rule highlight data (W4 renders it); timing diagram data taken from the worked-example vector.
- [ ] **C2.6** Worked examples from hand-derived vectors; one additional illustrative example per rule from the LBNL single-duct AHU dataset where a matching injected fault exists.
- [ ] **C2.7** Restore the energy-recovery rule (old FC16) only as `oba.ahu.erv-effectiveness` under C8; it is not a guideline condition and not in Open-FDD today.
- [ ] **C3.1** `scripts/sync_openfdd.py` (F5) generates draft cards into `rules/openfdd/<id>/card.yaml` from the registry (ids, roles, parameters, defaults, confirm times, gating) and the math tables. Generated fields are marked; hand-written teaching fields live in `notes.md` and are never overwritten.
- [ ] **C3.2** Hand-write the logic tree for each rule from the upstream SQL predicate and pandas twin, and record any disagreement between the two in `docs/upstream-findings.md`.
- [ ] **C3.3** Work in batches matching the inventory groups: AHU fault conditions (15, as variants of C2), other AHU and economizer (21), schedule and runtime (4), VAV and zone (13), fan-coil (9), plant (12), sensor validation and control loops (8), SQL-only summaries (6) and the remainder.
- [ ] **C3.4** Carry upstream's own caveats onto the pages: screening rules, known pandas and SQL divergences (SV-RATE), rules with high false-positive hours on fault-free data (#1998–#2003), near duplicates (ECON-4 and OA-1).
- [ ] **C3.5** For each of the 15 fault-condition variants, a comparison table against the `g36.mzvav` card: thresholds, averaging, full-load test, state logic.
- [ ] **C4.1** Cards `apar.r01` … `apar.r28` from NISTIR 6964 Table 3.1, grouped by mode (heating, cooling with outdoor air, mechanical cooling at 100 % outdoor air, mechanical cooling at minimum outdoor air, unknown, all occupied).
- [ ] **C4.2** A lesson on mode determination and on which rules drop out without a mixed-air sensor.
- [ ] **C4.3** Start from `../ace-s223-explorer/crates/s223-fdd/src/apar/catalog.rs`, which already encodes the expressions, modes and required signals; verify each against the NIST report.
- [ ] **C4.4** Cross-reference table: APAR rule to the G36 fault condition with the same physical idea.
- [ ] **C5.1** Cards `vpacc.airflow`, `vpacc.zone-temperature`, `vpacc.reheat-differential` from NISTIR 6964 section 4.
- [ ] **C5.2** A lesson on CUSUM control charts: normalisation, slack `k`, alarm limit `h`, reset when unoccupied, skipping the first occupied hour. An interactive CUSUM chart is the worked example.
- [x] **C5.3** Hand vectors and a qualified LBNL fan-powered terminal illustration are present: 72 independently authored condition fixtures and an actual 240-row source-pinned FPU crop. Raw clocks remain unqualified; no occupancy, baseline, entering sensor or VPACC verdict is inferred.
- [ ] **C6.1** Cards for the five economizer diagnostics and seven airside diagnostics from PNNL-27338, with the report's defaults and flow charts re-expressed as logic trees.
- [ ] **C6.2** Extract the hot-water loop diagnostics (five) and their thresholds from the report; these were not extracted during planning.
- [ ] **C6.3** Note where the VOLTTRON agent documentation gives different defaults from the report.
- [ ] **C6.4** A page mapping the five code-required economizer faults (California Title 24 JA6.3, IECC C403.5.5) to the rules in every family that detect them. The codes state requirements, not algorithms, so they get a mapping page, not rule cards.
- [ ] **C7.1** `g36.fcu.fc01` … `fc05` from the public Addendum e to Guideline 36-2024 (operating states heating, deadband, cooling, other). Note the addendum's own wording slip on FC5 and state the physical meaning.
- [ ] **C7.2** `g36.szvav.*`: which conditions apply and with what changes, including the corrections in Addendum p to the 2021 edition. Count to be confirmed from the source.
- [ ] **C8.1** For each legacy rule, decide: `superseded-by` an existing card (for example leaking cooling valve and `openfdd.vlv-1`; reheat valve leak and `openfdd.vav-reheat-leak`; mixed-air sensor checks and `openfdd.xs-mix`), or keep as `oba.<equipment>.<name>`.
- [ ] **C8.2** Kept rules are converted to SI and role names, given cards and vectors, and labelled with basis `oba-original`. Candidates with no sourced equivalent: fan belt slippage, pump cavitation, boiler short cycling detail, chiller condenser fouling, cooling tower fan failure.
- [ ] **C8.3** Remove or cite every dollar figure, percentage and the "production-ready" label from the old README text and the legacy documents.
- [ ] **C9.1** `rules/crosswalk.yaml`: for each physical fault idea, the cards in each family that address it, plus the matching open-control-library fault code. Drives the "variants" section and a portal browse-by-fault view.
- [ ] **C9.2** Identify well-known rules with no card in any family (for example chiller kW per ton degradation, evaporator and condenser approach, rogue-zone census, optimal-start checks) and add them as `oba.*` cards with cited definitions.
- [ ] **C9.3** Do not re-implement the 137 open-control-library rules wholesale; link to them.
- [ ] **C10.1** Turn `docs/legacy/FAULT_ROLLUP_GUIDE.md` and `WATER_AIR_FAULT_INTERCONNECTIONS.md` into a sourced lesson on masking, causal chains and suppression. Every reduction percentage and cost range is cited or removed.
- [ ] **C10.2** Express relationships as data in cards (`masks`, `maskedBy`, `mayCause`), used by the portal.
- [ ] **C10.3** The rollup code itself (`fault_hierarchy.py`, `fault_rollup.py`) is out of scope for the rule library 1.0; decide in F8 whether it becomes a separate package.
- [x] **C11.1** `docs/rule-review.md`: reviewer steps for moving a card from `draft` to `reviewed`: check each equation against the source, recompute the worked example by hand, check defaults and units, check that prose is original.
- [x] **C11.2** `scripts/review_table.py` generates an HTML and CSV review table of all cards, as the sibling quiz-review scripts do.
- [x] **C11.3** Tone check for lesson text following `../ace-s223-explorer/scripts/check-learning-tone.mjs`.
- [x] **W0.1** `web/` with `package.json`, `vite.config.ts`, `tsconfig.json`, ESLint and Prettier configs. Scripts: `dev`, `build` (`vue-tsc --noEmit && vite build`), `test`, `lint`, `format:check`.
- [x] **W0.2** Match sibling tool versions at start (Vue 3.5, TypeScript 5.9, Vite 7, `tsx --test`, Playwright); record them in `AGENTS.md`.
- [x] **W0.3** `scripts/build-wasm.sh` following the S223 explorer: `wasm-pack build packages/rust/crates/oba-wasm --target web --out-dir ../../../../web/pkg`.
- [x] **W0.4** `deploy.yml` builds WASM, content and the site, runs tests, then publishes to Pages.
- [x] **W0.5** A placeholder home page deployed to `https://ace-iot-solutions.github.io/open-building-analytics-wg/` (path follows the repo name decision).
- [x] **W1.1** Owner-adjusted requirement: original OBA stylesheet replaces the planned third-party vendor import. Original plan reference: Vendor `../ace-visual-system` into `web/src/vendor/ace/` with `manifest.json` (upstream revision and sha256 per file) and `scripts/check-ace-vendor.mjs` in the build, as the S223 explorer does. Host SCSS holds layout only.
- [ ] **W1.2** App shell: header, tab navigation, light and dark themes via `data-ace-theme`, hash router composable with deep links, a units toggle (SI or imperial display) stored locally.
- [ ] **W1.3** Shared components: `RuleStatusBadge`, `SourceBasisBadge`, `UnitValue` (formats a quantity in the chosen display unit from the SI value), `GlossaryLink`.
- [ ] **W2.1** `scripts/build_content.py` reads `rules/**/card.yaml`, `notes.md`, vectors and the conformance matrix and writes `web/src/data/generated/`: `rules.json` (index), one `rule-<id>.json` per rule, `sources.json`, `roles.json`, `crosswalk.json`. A `--check` mode fails on drift.
- [x] **W2.2** TypeScript types for the generated data are produced from the JSON Schemas (`web/src/lib/generated/`), with a drift check.
- [ ] **W2.3** Math: render LaTeX with KaTeX at build time to HTML strings stored in the generated data, so the runtime ships only the KaTeX stylesheet and fonts. Keep the LaTeX source for copy buttons and screen-reader text.
- [ ] **W2.4** Code: for each rule and language, extract the implementation file named in the card and highlight it at build time with Shiki. Add grammars for Axon and Modelica if Shiki lacks them.
- [ ] **W2.5** Notes markdown is converted at build time with a fixed, safe subset (headings, paragraphs, lists, links, inline math); no raw HTML.
- [x] **W3.1** Header: title, id, family, status badge, equipment, sources.
- [x] **W3.2** What it detects and why it matters.
- [x] **W3.3** Schematic with the rule's points highlighted (W4).
- [x] **W3.4** Math block with symbol table; hovering a symbol highlights the point on the schematic and the parameter in the table.
- [x] **W3.5** Logic diagram and timing diagram (W4).
- [x] **W3.6** **Interactive example**: the worked-example vector plotted as trends (custom SVG, following the siblings' `TrendChart` components) with the raw and confirmed fault bands underneath; parameter sliders re-run the rule in the WASM worker and update the bands live; a scrubber shows the numeric evaluation of the expression at the selected sample.
- [x] **W3.7** Parameters table with defaults, ranges, default source and display-unit conversion.
- [x] **W3.8** False positives, likely causes, next checks.
- [x] **W3.9** Variants table (from the crosswalk) with differences.
- [x] **W3.10** Implementations: tabs for Python, Rust, SQL, R, Axon, CDL, each with highlighted code, a copy button, a link to the file in the repository and its conformance status. A missing or inexpressible implementation shows the reason, not an empty tab.
- [x] **W3.11** Vectors: list with download links.
- [ ] **W4.1** Equipment schematics as Vue SVG components driven by data: multi-zone AHU first, then VAV terminal, fan-coil, chilled-water plant, hot-water plant, cooling tower. Each role in `spec/roles` has an anchor id on the schematic so any rule can highlight its points. Start from the artwork approach in `../ace-hmi-primer` (`AnimatedAhu.vue`) and the S223 explorer; all artwork is original.
- [ ] **W4.2** Logic diagram rendered from the S4 graph description: comparison and boolean blocks with inputs on the left and the fault output on the right. Reuse layout ideas from `../ace-cdl-explorer/web/src/lib/graphRouting.ts`.
- [ ] **W4.3** Timing diagram component: raw fault, holdoff window, confirmation delay, confirmed fault, and gaps, drawn from a vector.
- [x] **W4.4** Operating-state diagram for the G36 AHU set, showing which fault conditions are active in which state.
- [ ] **W4.5** Every diagram has a text alternative generated from the same data.
- [x] **W5.1** `web/src/data/lessons/*.json` and `contracts/content.md` in this repo.
- [x] **W5.2** Lesson outline: 1. What rule-based fault detection is, and what it is not. 2. Reading an air handler: sensors, actuators and operating states. 3. Anatomy of a rule: inputs, thresholds, tolerances, gates, persistence. 4. Sensor error and why the equations carry tolerance terms. 5. Guideline 36 fault conditions as a system. 6. Time: sampling, gaps, averaging, confirmation, batch and streaming. 7. Economizers and their faults. 8. Terminal units and zones; control charts. 9. Plants: chilled water, condenser water, hot water. 10. Sensor validation: range, flatline, spike, stale. 11. From data model to rule: roles, Brick, Haystack and 223 bindings. 12. Alarm fatigue: masking, causal chains and rollup. 13. One rule in six languages: what changes and what must not. 14. Tuning, false positives and measuring rule quality.
- [x] **W5.3** Each lesson embeds at least one live demo that reuses the rule-page interactive component.
- [x] **W6.1** `#rules`: searchable, filterable list (family, equipment, category, required roles, status, language availability).
- [x] **W6.2** Browse by fault idea using the crosswalk, and "rules I can run": pick the points you have and see which rules become available.
- [x] **W6.3** Family landing pages with the source, scope and limits of each family.
- [x] **W7.1** Upload a CSV (processed locally in the browser, never uploaded), choose equipment type, map columns to roles with unit selection and conversion to SI, choose rules, run in the worker.
- [x] **W7.2** Results: per-rule status and fault hours, trend view with fault bands, export of results as CSV and of the mapping as JSON.
- [x] **W7.3** Bundled sample datasets: the conformance worked examples and the curated LBNL extract.
- [x] **W7.4** Clear statement that results are educational screening output.
- [x] **W8.1** `#conformance`: the rule-by-language matrix from `conformance.json`, with reasons for gaps, the spec version, the upstream Open-FDD pin and the build commit.
- [x] **W9.1** `web/src/data/glossary.ts` with typed entries and inline `GlossaryLink` on first use.
- [x] **W9.2** Quiz bank JSON with schema, revisions, source ids and lesson links; review-table generation and `quiz:review:check`, following the siblings.
- [ ] **W9.3 — Deferred by owner.** Learner quiz/results/receiver/analytics are outside active scope; the static bank remains an unused draft. No receiver or local-results default is adopted.
- [x] **W10.1** `web/public/llms.txt` as a task index, `capabilities.json`, `agent-guide.html`, `schemas/` (rule card, vector, results), `sitemap.xml`, `robots.txt`, `site.webmanifest`.
- [x] **W10.2** A stable machine-readable catalog: `rules.json` and per-rule JSON at fixed paths, documented in `llms.txt`, so tools can fetch rule definitions without scraping.
- [ ] **W11.1** Playwright tests for navigation, the rule page and the playground, with `@axe-core/playwright` checks as in the S223 explorer.
- [ ] **W11.2** Keyboard operation of sliders, tabs and the scrubber; reduced-motion support.
- [ ] **W11.3** Budgets: compressed WASM under 2 MiB, initial script under 300 KiB compressed, rule data loaded per page. Record measurements in `docs/evidence/web-budgets.md`.
- [x] **PY0.1** `src/open_building_analytics/core/`: `timebase.py` (held intervals, gaps), `gates.py`, `confirm.py`, `smoothing.py`, `result.py` (`RuleResult` with series and summary), `status.py`.
- [x] **PY0.2** `src/open_building_analytics/cards.py`: pydantic models for the card, loaded from packaged card data (cards are copied into the wheel at build time by a hatch build hook).
- [x] **PY0.3** Public API: `run(rule_id, frame, params=None) -> RuleResult`, `list_rules()`, `describe(rule_id)`. Input frame is indexed by UTC timestamp with role-named columns.
- [x] **PY0.4** Unit tests for each pipeline stage against the numeric examples in `spec/semantics.md`.
- [x] **PY1.1** `rules/g36/mzvav/fc01.py`, `fc04.py`, and the sensor flatline rule.
- [x] **PY1.2** `python -m open_building_analytics.conformance --rules <glob> --out results.json`.
- [x] **PY1.3** pytest parametrised over vectors so failures name the rule and case.
- [x] **PY2.1** FC1–FC15 with averaged inputs, operating-state determination in `core/operating_state.py`, and tests for the state logic on its own.
- [ ] **PY3.1** Implement `openfdd.*` rules natively against the spec semantics chosen in each card.
- [ ] **PY3.2** `tests/differential/test_against_openfdd.py`: install upstream `open-fdd[oracle]` at the pinned version in an isolated environment (a separate uv group, never a runtime dependency) and compare summaries on the upstream parity dataset and on our vectors.
- [ ] **PY3.3** `tests/differential/known_differences.json`: each accepted difference with rule, cause and upstream issue link. An unexplained difference fails the test.
- [ ] **PY4.1** `open_building_analytics.compat`: `run_analysis(data_df, params, output_col)` and `generate_sample_config()` for every rule, generated from the card, so the original working-group interface keeps working. Document the mapping to the new API.
- [ ] **PY4.2** Migrate or retire legacy rule modules as C8 decides each one.
- [ ] **PY5.1** APAR, VPACC (with `core/cusum.py`), AIRCx, G36 single-zone and fan-coil, `oba.*`.
- [x] **RS0.1** Read `../ace-s223-explorer/crates/s223-fdd` (`apar/`, `guideline36/`, about 3,000 lines) and decide per the owner (decision 3): port its kernels into `oba-rules` and have the S223 explorer depend on the published crate later (recommended), or keep them separate and only share vectors.
- [x] **RS0.2** Record the decision and a comparison of its G36 semantics against `spec/semantics.md` in `docs/evidence/s223-fdd-comparison.md`. That crate binds by graph query and returns applicable, not applicable or unknown; the three-valued result maps directly to our spec.
- [x] **RS0.3** Data model: rule kernels take slices of `f64` timestamps and `Option<f64>` (or NaN-coded) columns, not a dataframe type. Polars is not a dependency of `oba-rules`; its crate has frequent breaking releases and no supported browser build. An optional `oba-polars` adapter can come later.
- [x] **RS1.1** `oba-rules/src/core/` mirroring the Python stage modules; a `Rule` trait with `evaluate(&Inputs, &Params) -> RuleOutput` (batch) and a `State` type with `step(sample) -> SampleOutput` (streaming). Batch is defined as a fold of `step`, which gives the batch and streaming agreement the spec requires.
- [x] **RS1.2** Slice rules in `oba-rules/src/rules/g36/mzvav/fc01.rs`, `fc04.rs`, and the flatline rule.
- [x] **RS1.3** Card metadata compiled in from generated Rust (`build.rs` reads cards), with a drift check.
- [x] **RS1.4** `oba-cli conformance --rules <glob> --out results.json`.
- [x] **RS2.1** `oba-wasm`: `cdylib` and `rlib`, `wasm-bindgen`, functions `list_rules()`, `describe(rule_id)`, `run(rule_id, inputs, params)`. Inputs cross as typed arrays (one `Float64Array` per role with NaN for missing); outputs as typed arrays plus a small JSON summary. Avoid large JSON strings for series.
- [x] **RS2.2** TypeScript types via ts-rs into `web/src/lib/generated/`, with a `--check` drift gate.
- [x] **RS2.3** `web/src/workers/engine.worker.ts` and a typed client; the worker contract is documented in `contracts/runtime-api.md`.
- [x] **RS2.4** `wasm-pack` pinned to the version used in the S223 explorer.
- [x] **RS3.1** FC1–FC15, by port or new code per RS0, verified against vectors.
- [ ] **RS4.1** `oba-cli run --rule <id> --input data.csv --map mapping.json`.
- [ ] **RS4.2** Open-FDD family, APAR, VPACC, AIRCx and the rest; publish `oba-rules` to crates.io at M4.
- [ ] **RS4.3** Document the streaming API for edge use (no allocation per step after initialisation).
- [x] **SQL0.1** `packages/sql/README.md`: the input contract (a relation `history(equipment_id, timestamp_utc, <role columns>)` in SI), the output contract, and the parameter mechanism. Parameters are supplied as a one-row `params` relation joined into the query, not by string templating, so rule files are plain SQL that can be read and run as-is.
- [x] **SQL0.2** Output forms: every rule provides a **series** query (one row per sample with `raw` and `confirmed`) for teaching and Level 2 conformance, and a **summary** query built on it.
- [x] **SQL0.3** Shared fragments as views or macros under `packages/sql/lib/`: held seconds and gap flags, streak identification (gaps and islands), elapsed-time confirmation, trailing time-window mean.
- [x] **SQL0.4** Harness `packages/sql/harness/run.py`: loads a vector into DuckDB in process, runs the rule, writes conformance results. A PostgreSQL job runs the same files against a service container in CI. The harness is Python but contains no rule logic.
- [x] **SQL0.5** `scripts/check_sql_portability.py`: every rule file executes on both engines; a denylist of non-portable functions (upstream hit this with `BOOL_OR` on SQLite, issue #1896).
- [x] **SQL1.1** `rules/g36/mzvav/fc01.sql`, `fc04.sql`, and the flatline rule, each with series and summary forms.
- [x] **SQL2.1** FC1–FC15. Operating state derived in a shared view.
- [ ] **SQL3.1** For each `openfdd.*` rule, our file is a readable teaching form (series and summary) written to our contracts. The rule page links upstream's production SQL at the pinned commit.
- [ ] **SQL3.2** Differential test: run upstream's rendered SQL (via its `render_rule.py`, executed in an isolated environment at the pinned version) and ours on the parity dataset in DuckDB; compare summaries; list accepted differences with causes.
- [ ] **SQL3.3** Track upstream issue #1943 (named SQL blocks). If upstream's blocks converge with our fragments, propose sharing them.
- [ ] **SQL4.1** APAR, VPACC (CUSUM as a recursive or windowed form; if neither is portable, mark Level 1 with the reason), AIRCx, the rest.
- [ ] **SQL4.2** Optional: a dbt package layout, only if a user asks for it.
- [x] **R0.1** Standard package layout (`DESCRIPTION`, `NAMESPACE` via roxygen2, `R/`, `tests/testthat/`, `inst/cards/`). testthat 3rd edition. Lint with `lintr`, format with `styler` or `air`.
- [x] **R0.2** Decide the data idiom and record it in `packages/r/README.md`. Recommendation: `data.table` for the core (`rleid` for streaks, `frollmean` for windows, `shift` for lags), because elapsed-time confirmation is a run-length problem; accept data frames and tibbles at the public boundary and return a data frame. Use `slider::slide_index_*` only where a true time-indexed window is needed.
- [x] **R0.3** `R/core-*.R` mirroring the stage names in `spec/semantics.md`.
- [x] **R0.4** Public API: `oba_run(rule_id, data, params = list())`, `oba_rules()`, `oba_describe(rule_id)`. Timestamps are `POSIXct` in UTC.
- [x] **R0.5** Card data copied into `inst/cards/` at build time with a drift check.
- [x] **R0.6** CI job: `R CMD check` with no warnings on the current release and the previous one.
- [x] **R1.1** `R/rule-g36-mzvav-fc01.R`, `fc04`, and the flatline rule.
- [x] **R1.2** `Rscript packages/r/conformance/run.R --rules <glob> --out results.json`.
- [x] **R2.1** FC1–FC15 and operating-state determination.
- [ ] **R3.1** Open-FDD family, APAR, VPACC, AIRCx.
- [ ] **R3.2** A vignette that walks one rule end to end with the LBNL extract and base or ggplot2 graphics.
- [ ] **R3.3** Publish through r-universe; treat CRAN submission as a later owner decision.
- [x] **AX0.1** `packages/axon/container/Containerfile`: Haxall at a pinned release on a pinned Java base, built with Podman. Record the image digest. Cache it in CI.
- [x] **AX0.2** Harness `packages/axon/harness/`: load a vector as a grid (Zinc or CSV), evaluate the rule function through `axonsh` (or the Haxall evaluation API from a small Fantom script), read the result grid, write conformance results. Decide between scripted `axonsh` and Fantom `HxTest` classes after a spike; record the choice.
- [x] **AX0.3** Define the data shape in `packages/axon/README.md`: input is a history grid with a `ts` column and one column per role; numbers carry units; missing values are null; output is a grid with `ts`, `raw`, `confirmed`, plus a summary dict in grid meta.
- [x] **AX0.4** Unit handling: Axon numbers carry units. Inputs are validated to be in the canonical SI unit for each role; the rule does not convert.
- [x] **AX1.1** A Xeto lib (name per F6, recommended `aceiot.oba`) declaring each rule as a `Func` spec with its Axon source, parameter metadata from the card and documentation text.
- [x] **AX1.2** Core Axon functions for the stages: held intervals and gaps, streak detection, elapsed-time confirmation, trailing mean. Write them as folds over rows so they are streaming-friendly.
- [x] **AX1.3** Generate the lib's metadata (function docs, parameter defaults) from cards with a drift check; the Axon bodies are hand-written.
- [x] **AX2.1** The three slice rules, then FC1–FC15, one Axon function per rule.
- [x] **AX2.2** A short guide `packages/axon/docs/using-with-haxall.md`: reading history with `hisRead`, mapping points to roles by tags using the Haystack bindings from `spec/roles`, running a rule, writing results as a history or a derived point.
- [x] **AX3.1** README records real pod packaging/typed binding. All185 existing Axon bodies are preserved;16canonical bindings pass actual installed-pod checks. No numerical Fantom kernel is selected.
- [x] **AX3.2** Four actual one-year/minute stage profiles with hand-derived endpoints are preserved. No unmet latency SLO was established; acceleration remains an optional measured choice, not a fabricated requirement.
- [ ] **AX4.1** Run the same Axon sources and vectors on Coldxall through a second harness target; publish results as a separate matrix column.
- [ ] **AX4.2** Any Axon construct Coldxall does not yet support is reported to that project, not worked around in rule code, unless the workaround is also idiomatic on Haxall.
- [ ] **AX4.3** Offer the rule library's vectors to Coldxall's Axon conformance suite as real-world cases.
- [ ] **AX4.4** Portal wording about Coldxall follows owner decision 4 while its repository is private.
- [ ] **AX5.1** Open-FDD family, APAR, VPACC, AIRCx. The GPL-licensed 2016 SkySpark APAR repository is not a code source (F3).
- [ ] **CDL0.1** Evaluate `jscott3201/open-control-library` (137 fault rules as CXF with vectors, Apache-2.0, early access) and its Rust engine: which of our rules it already covers, block vocabulary, vector format. Decide per rule family whether to link, to contribute, or to author our own. Record in `docs/evidence/cdl-prior-art.md`. Contact the maintainer (owner decision 6).
- [x] **CDL0.2** Confirm by reading file contents that the Modelica Buildings Library has no Guideline 36 fault condition blocks (planning found only alarm blocks, by path). If any exist, use them as the reference.
- [x] **CDL0.3** `packages/cdl/README.md`: the expressibility rules above, the input and output connector convention (one real input per role in SI, one boolean valid input per role, parameters as CDL parameters with card defaults, boolean outputs `raw` and `confirmed`), and the fixed sample period assumption.
- [x] **CDL0.4** Depend on the published `cdl-model`, `cdl-cxf`, `cdl-blocks` and `cdl-exec` crates (0.2.0) from `../ace-cdl-explorer` for parsing, CXF import and export, and execution.
- [x] **CDL1.1** Author FC1 and the flatline rule as CDL composites by hand; export CXF to `packages/cdl/rules/<id>.jsonld`. FC4 (state-change counting in a trailing hour) is the test of the counter and timer blocks.
- [x] **CDL1.2** Validate each against the bundled CXF core vocabulary with `cdl validate`.
- [x] **CDL2.1** `packages/cdl/generator/` (Rust, using `cdl-model`): translate an S4 logic tree and the card's pipeline stages into a CDL composite. Mapping table from each S4 operator to elementary blocks lives in `packages/cdl/docs/operator-mapping.md`.
- [x] **CDL2.2** Generated output for the slice rules must be equivalent to the hand-built versions under execution (CDL3).
- [x] **CDL2.3** Layout hints so the generated diagram is readable in `../ace-cdl-explorer`'s editor.
- [x] **CDL3.1** Conformance runner: resample each vector to the fixed period, execute the CXF graph with `cdl-exec` (`cdl run graph.jsonld --inputs x.csv --dt <period> --trace`), and compare the boolean outputs with the expected series. Vectors with irregular sampling or gaps are run only where the valid inputs can represent them; skipped cases are reported as skipped, with reason.
- [x] **CDL3.2** Results feed the matrix as the CDL column.
- [x] **CDL4.1** Emit `.mo` for each rule using the approach in `../ace-s223-explorer/crates/cdl-modelica` (`Buildings.Controls.OBC.CDL.Interfaces` connectors, units, a `uses(Buildings(...))` annotation).
- [x] **CDL4.2** CI check that generated Modelica translates with `modelica-json` (v2.0.0 at planning time) to CXF, and that the result is structurally equal to ours.
- [ ] **CDL5.1** Open-FDD family where expressible, APAR, VPACC (CUSUM), AIRCx.
- [ ] **CDL5.2** Publish the list of inexpressible rules with reasons on the conformance page.

## Cross-cutting closure gates

- [ ] Preserve M1-before-breadth dependency gate and accept all milestone outcomes M0–M6 against the roadmap.
- [ ] Verify every inventory count, every fourteen-item rule-page definition of done and all named per-package acceptance paragraphs; three slice rules cannot establish broad catalog coverage.
- [x] Preserve recorded owner approvals of repo/package names, future S223 kernel home, ACE-led collaboration, R maintainer identity and quiz deferral. Archive/private-runtime publication/outreach holds remain separate. Confirmations are distinct from registry reservations or package publication.
- [ ] Verify clean-clone gates, genuine independent boundary review, per-language result schemas/current corpus digests, mutation/failure-injection behavior and complete matrix evidence.
- [ ] Complete required branch/PR/squash review, actual Pages publication, package reservations/releases and published installability; local builds are insufficient.
- [ ] Re-run this requirement audit after all edits and only mark the goal complete when every explicit requirement has current authoritative evidence.

The additional LBNL FC06/08/10/14 illustrations now pass local source/hash/
conversion checks and nine focused browsers on the combined W7/Axon snapshot;
[receipt](lbnl-additional/root-integration.json). They remain observation-only,
with missing assessment evidence explicit. Remote/public acceptance and C2
completeness remain open.
