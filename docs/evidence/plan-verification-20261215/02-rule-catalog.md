# Verification ledger: rule catalog

Audit base: `0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`, 2026-12-15. [Scope and priorities](README.md).
Original requirements: [02-rule-catalog.md](../../plans/02-rule-catalog.md). Original checkboxes are unchanged.

Package states apply only to the explicit scope below. A verified native slice does not complete later families.

| Package | State | Concrete evidence | Scope / remaining work |
|---|---|---|---|
| C0 | partial | [Evidence](../g36-traceability.md) | Accepted public addenda/Open-FDD/LBNL witnesses remain valid; pin and review every remaining family claim, threshold, applicability and link. No licensed full-G36 verification claimed. |
| C1 | verified | [Evidence](../../../rules/index.yaml) | Stable IDs and generated authoritative index exist; inventory targets remain unmet under family work. |
| C2 | partial | [Evidence](../fc13-fc15-live-acceptance.md) | 15 reviewed native AHU cards accepted; finish an explicit 15-by-14 page-definition ledger and per-rule additional applicable LBNL example or honest source/data gap. Five observational crops do not cover all 15. |
| C3 | partial | [Evidence](../source-screening-native-admission/pr42-composition/README.md) | 21 of89 Open-FDD cards/native Python/Rust;15 native PostgreSQL/R/Axon. Author remaining 68 cards, upstream comparison tables and full83 pandas/six SQL-only differential coverage. |
| C4 | partial | [Evidence](../apar-native-admission/composition81/README.md) | 28 draft APAR definitions and351 cases now have native Python/Rust. Complete SQL/R/Axon/CDL, dedicated mode teaching/page review and source-state review; native success does not close28 pages. |
| C5 | partial | [Evidence](../vpacc-current-admission/README.md) | 3 draft definitions,72 hand cases,115 binding controls and crop exist; all six native capabilities remain absent. Implement commissioned CUSUM, then full page/source acceptance. |
| C6 | pending | [Evidence](../../../docs/plans/02-rule-catalog.md) | No AIRCx card at audited main.17 definitions/native implementations, thresholds/default comparison and code-required economizer mapping remain. Private C6 admission is not merged acceptance. |
| C7 | partial | [Evidence](../unitary-current-admission/README.md) | 5 FCU+14 single-zone draft cards,470 literal fixtures and57 diagrams exist; all native capabilities remain absent. Implement bound operating-state/assessment/suppression semantics and full page review. |
| C8 | partial | [Evidence](../legacy-c8-reconciliation/review.md) | All 17 retirements blocked;3 source-concept migrations and14 candidate originals need decisions, SI definitions/cards/seven vectors/caller migration. Resolve4 historical variants and remaining legacy support code; actually empty legacy. |
| C9 | partial | [Evidence](../../../rules/crosswalk.yaml) | Current crosswalk is partial; finish family physical-idea/non-equivalence map and OCL links, review uncatalogued candidates with public definitions. Existing list is not blanket source verification. |
| C10 | pending | [Evidence](../../../docs/legacy/FAULT_ROLLUP_GUIDE.md) | Historical narratives remain; author sourced causal/rollup teaching, qualified masks/maskedBy/mayCause data and decide separate rollup package. Static lesson alone does not implement this content package. |
| C11 | verified | [Evidence](../c11-review-workflow/README.md) | Review instructions, generated tables/tone tooling and named scoped M2 agent reviews accepted. No fabricated human signoff or automatic originality claim. |

## Individual feature ledger

Feature IDs count the original plan checkboxes in source order within each package. Read each alongside its package evidence and remaining scope. `partial` means the feature has unfinished scope; it does not assert that all its artifacts are absent. `verified` remains limited to the recorded corpus/revision and explicit acceptance, never future breadth.

| Feature | State | Original requirement |
|---|---|---|
| C0.1 | verified | `docs/content-source-policy.md`, modelled on `../ace-s223-explorer/docs/content-source-policy.md` and `../ace-hmi-primer/docs/content-maintenance.md`: original prose only; no reproduced tables or clause text from ASHRAE documents; short marked quotations with a locator only where needed; basis labels (`published-standard`, `public-addendum`, `government-report`, `open-source-code`, `engineering-practice`, `oba-original`); licensed PDFs kept in a gitignored `sources-licensed/`. |
| C0.2 | partial | `spec/sources.json`: id, citation, URL, licence, access date, sha256 of the pinned file for free documents. Initial entries: NISTIR 6964, 6994 and 7365; PNNL-27338 and PNNL-19104; the public G36 addenda (u to 2018; p to 2021; e, h and k to 2024); Open-FDD at the pinned commit; LBNL FDD datasets and the Scientific Data paper; Title 24 JA6.3; the OBC CDL specification; VOLTTRON economizer and airside applications; open-control-library. |
| C0.3 | verified | Resolve the unverified items from the roadmap: G36 section numbers for each equipment type, the operating-state applicability of each fault condition, and the published default values, using a licensed copy of Guideline 36-2024 (owner decision 8) or, failing that, only what the public addenda state. Record the result in `docs/evidence/g36-traceability.md`. |
| C0.4 | partial | `scripts/check_sources.py`: every card source id resolves; pinned hashes match; links respond. |
| C1.1 | verified | Write the scheme into `spec/README.md`; ids are lower case, dot separated, stable. |
| C1.2 | verified | `rules/index.yaml` generated from cards; `rule-inventory.md` is checked against it in CI once cards exist. |
| C2.1 | partial | Shared lesson material (also used by W5): the AHU schematic and its sensors; the operating states and how they are determined; why each equation carries sensor-error and fan-heat terms (error propagation, including the root-sum-square form); averaging and alarm delay. |
| C2.2 | partial | One card and notes file per fault condition under `rules/g36.mzvav/fc01` … `fc15`. Parameters use the guideline's published SI defaults with `defaultSource` set; the card states where Open-FDD's defaults differ and links the `openfdd.*` variant. |
| C2.3 | partial | Math: write LaTeX from the logic tree and check it against upstream's `rule_math_a.py` entries. Do not copy the old `latex_generator.py` strings from the stale fork; they contain sign and min/max errors (FC2, FC3, FC13). |
| C2.4 | partial | Decide and document, per fault condition, the evaluation stages (S3): averaged inputs, the operating-state gate, mode-change suppression and alarm delay. |
| C2.5 | partial | Figures: one base AHU schematic with per-rule highlight data (W4 renders it); timing diagram data taken from the worked-example vector. |
| C2.6 | partial | Worked examples from hand-derived vectors; one additional illustrative example per rule from the LBNL single-duct AHU dataset where a matching injected fault exists. |
| C2.7 | partial | Restore the energy-recovery rule (old FC16) only as `oba.ahu.erv-effectiveness` under C8; it is not a guideline condition and not in Open-FDD today. |
| C3.1 | partial | `scripts/sync_openfdd.py` (F5) generates draft cards into `rules/openfdd/<id>/card.yaml` from the registry (ids, roles, parameters, defaults, confirm times, gating) and the math tables. Generated fields are marked; hand-written teaching fields live in `notes.md` and are never overwritten. |
| C3.2 | partial | Hand-write the logic tree for each rule from the upstream SQL predicate and pandas twin, and record any disagreement between the two in `docs/upstream-findings.md`. |
| C3.3 | partial | Work in batches matching the inventory groups: AHU fault conditions (15, as variants of C2), other AHU and economizer (21), schedule and runtime (4), VAV and zone (13), fan-coil (9), plant (12), sensor validation and control loops (8), SQL-only summaries (6) and the remainder. |
| C3.4 | partial | Carry upstream's own caveats onto the pages: screening rules, known pandas and SQL divergences (SV-RATE), rules with high false-positive hours on fault-free data (#1998–#2003), near duplicates (ECON-4 and OA-1). |
| C3.5 | partial | For each of the 15 fault-condition variants, a comparison table against the `g36.mzvav` card: thresholds, averaging, full-load test, state logic. |
| C4.1 | partial | Cards `apar.r01` … `apar.r28` from NISTIR 6964 Table 3.1, grouped by mode (heating, cooling with outdoor air, mechanical cooling at 100 % outdoor air, mechanical cooling at minimum outdoor air, unknown, all occupied). |
| C4.2 | partial | A lesson on mode determination and on which rules drop out without a mixed-air sensor. |
| C4.3 | partial | Start from `../ace-s223-explorer/crates/s223-fdd/src/apar/catalog.rs`, which already encodes the expressions, modes and required signals; verify each against the NIST report. |
| C4.4 | partial | Cross-reference table: APAR rule to the G36 fault condition with the same physical idea. |
| C5.1 | partial | Cards `vpacc.airflow`, `vpacc.zone-temperature`, `vpacc.reheat-differential` from NISTIR 6964 section 4. |
| C5.2 | partial | A lesson on CUSUM control charts: normalisation, slack `k`, alarm limit `h`, reset when unoccupied, skipping the first occupied hour. An interactive CUSUM chart is the worked example. |
| C5.3 | partial | No public VPACC dataset was found; build vectors by hand and illustrate with the LBNL fan-powered terminal data. |
| C6.1 | pending | Cards for the five economizer diagnostics and seven airside diagnostics from PNNL-27338, with the report's defaults and flow charts re-expressed as logic trees. |
| C6.2 | pending | Extract the hot-water loop diagnostics (five) and their thresholds from the report; these were not extracted during planning. |
| C6.3 | pending | Note where the VOLTTRON agent documentation gives different defaults from the report. |
| C6.4 | pending | A page mapping the five code-required economizer faults (California Title 24 JA6.3, IECC C403.5.5) to the rules in every family that detect them. The codes state requirements, not algorithms, so they get a mapping page, not rule cards. |
| C7.1 | partial | `g36.fcu.fc01` … `fc05` from the public Addendum e to Guideline 36-2024 (operating states heating, deadband, cooling, other). Note the addendum's own wording slip on FC5 and state the physical meaning. |
| C7.2 | partial | `g36.szvav.*`: which conditions apply and with what changes, including the corrections in Addendum p to the 2021 edition. Count to be confirmed from the source. |
| C8.1 | partial | For each legacy rule, decide: `superseded-by` an existing card (for example leaking cooling valve and `openfdd.vlv-1`; reheat valve leak and `openfdd.vav-reheat-leak`; mixed-air sensor checks and `openfdd.xs-mix`), or keep as `oba.<equipment>.<name>`. |
| C8.2 | partial | Kept rules are converted to SI and role names, given cards and vectors, and labelled with basis `oba-original`. Candidates with no sourced equivalent: fan belt slippage, pump cavitation, boiler short cycling detail, chiller condenser fouling, cooling tower fan failure. |
| C8.3 | verified | Remove or cite every dollar figure, percentage and the "production-ready" label from the old README text and the legacy documents. |
| C9.1 | partial | `rules/crosswalk.yaml`: for each physical fault idea, the cards in each family that address it, plus the matching open-control-library fault code. Drives the "variants" section and a portal browse-by-fault view. |
| C9.2 | partial | Identify well-known rules with no card in any family (for example chiller kW per ton degradation, evaporator and condenser approach, rogue-zone census, optimal-start checks) and add them as `oba.*` cards with cited definitions. |
| C9.3 | partial | Do not re-implement the 137 open-control-library rules wholesale; link to them. |
| C10.1 | pending | Turn `docs/legacy/FAULT_ROLLUP_GUIDE.md` and `WATER_AIR_FAULT_INTERCONNECTIONS.md` into a sourced lesson on masking, causal chains and suppression. Every reduction percentage and cost range is cited or removed. |
| C10.2 | pending | Express relationships as data in cards (`masks`, `maskedBy`, `mayCause`), used by the portal. |
| C10.3 | pending | The rollup code itself (`fault_hierarchy.py`, `fault_rollup.py`) is out of scope for the rule library 1.0; decide in F8 whether it becomes a separate package. |
| C11.1 | verified | `docs/rule-review.md`: reviewer steps for moving a card from `draft` to `reviewed`: check each equation against the source, recompute the worked example by hand, check defaults and units, check that prose is original. |
| C11.2 | verified | `scripts/review_table.py` generates an HTML and CSV review table of all cards, as the sibling quiz-review scripts do. |
| C11.3 | verified | Tone check for lesson text following `../ace-s223-explorer/scripts/check-learning-tone.mjs`. |

No numerical tests, native runners, remote workflows or publication were executed by this documentation audit. Existing receipts remain attributed to their actual authors/revisions.
