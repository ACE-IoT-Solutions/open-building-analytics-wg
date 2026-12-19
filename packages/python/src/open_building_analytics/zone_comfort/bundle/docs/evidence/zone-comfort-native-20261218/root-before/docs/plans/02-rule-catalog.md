# 02 — Rule catalog and content

Workstream C. Produces the rule cards and the teaching content for every rule: description, math,
diagrams, worked examples and provenance. The list of rules is in
[rule-inventory.md](rule-inventory.md). Roadmap: [README.md](README.md).

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| C0 | Source policy and source register | F3 | M | M0 |
| C1 | Family and id scheme | S1 | S | M0 |
| C2 | G36 multi-zone AHU fault conditions (15) | C0, S1–S5 | XL | M1 (3 rules), M2 (all) |
| C3 | Open-FDD catalog (89) | C2, F5 | XL | M4 |
| C4 | NIST APAR (28) | C2 | L | M5 |
| C5 | NIST VPACC (3) | C2, S4 `cusum` | M | M5 |
| C6 | PNNL AIRCx (17) | C2 | L | M5 |
| C7 | G36 single-zone AHU and fan-coil conditions | C2, C0 | M | M5 |
| C8 | Legacy rules in this repo (17) | C1 | M | M5 |
| C9 | Generic and cross-referenced rules | C3 | M | M5 |
| C10 | Fault relationships and alarm rollup content | C3 | M | M5 |
| C11 | Review workflow | C0 | S | M2 |

## Definition of done for a rule page

Every rule, in every family, is complete only when its card and notes supply all of the following.
This list is also the PR checklist (F4).

1. **Plain description**: what the rule detects, in two or three sentences a technician would use.
2. **Why it matters**: the energy, comfort or equipment consequence, with a citation for any number.
3. **Applicability**: equipment types, required sensors, operating states, and when the rule is
   silent.
4. **Inputs**: roles with units, and what to do when an optional input is missing.
5. **Math**: the governing expression in LaTeX with a symbol table, matching the logic tree.
6. **Diagrams**: (a) the equipment schematic with the rule's sensors and actuators highlighted,
   (b) the logic diagram, (c) a timing diagram showing raw fault, holdoff and confirmation.
7. **Parameters**: each with unit, default, range, and where the default comes from.
8. **Worked example**: one fault vector walked through numerically, sample by sample.
9. **False positives and limits**: known ways the rule misfires, and tuning advice.
10. **Likely causes and next checks**: what a person should look at when it fires.
11. **Variants**: links to the same idea in other families, with the differences stated.
12. **Provenance**: sources with locators and basis labels; licence note.
13. **Implementations**: status per language; each shown implementation passes conformance.
14. **Vectors**: the minimum set from S5, downloadable.

## C0 — Source policy and source register

**Depends on:** F3. **Size:** M. **Milestone:** M0.
Goal: we know what we may say, quote and copy from each source before writing content.

- [ ] `docs/content-source-policy.md`, modelled on `../ace-s223-explorer/docs/content-source-policy.md`
      and `../ace-hmi-primer/docs/content-maintenance.md`: original prose only; no reproduced tables
      or clause text from ASHRAE documents; short marked quotations with a locator only where needed;
      basis labels (`published-standard`, `public-addendum`, `government-report`, `open-source-code`,
      `engineering-practice`, `oba-original`); licensed PDFs kept in a gitignored `sources-licensed/`.
- [ ] `spec/sources.json`: id, citation, URL, licence, access date, sha256 of the pinned file for
      free documents. Initial entries: NISTIR 6964, 6994 and 7365; PNNL-27338 and PNNL-19104; the
      public G36 addenda (u to 2018; p to 2021; e, h and k to 2024); Open-FDD at the pinned commit;
      LBNL FDD datasets and the Scientific Data paper; Title 24 JA6.3; the OBC CDL specification;
      VOLTTRON economizer and airside applications; open-control-library.
- [ ] Resolve the unverified items from the roadmap: G36 section numbers for each equipment type, the
      operating-state applicability of each fault condition, and the published default values, using
      a licensed copy of Guideline 36-2024 (owner decision 8) or, failing that, only what the public
      addenda state. Record the result in `docs/evidence/g36-traceability.md`.
- [ ] `scripts/check_sources.py`: every card source id resolves; pinned hashes match; links respond.

Acceptance: every claim in the M1 slice cards cites a register entry; nothing in `rules/` or `web/`
reproduces an ASHRAE table. Risks: without a licensed copy, G36 cards carry a visible "not checked
against the guideline text" label.

## C1 — Family and id scheme

**Depends on:** S1. **Size:** S. **Milestone:** M0.

| Family prefix | Source | Count |
|---|---|---|
| `g36.mzvav` | Guideline 36 multi-zone VAV AHU fault conditions | 15 |
| `g36.szvav` | Guideline 36 single-zone VAV AHU fault conditions | to confirm in C7 |
| `g36.fcu` | Guideline 36-2024 Addendum e fan-coil fault conditions | 5 |
| `openfdd` | Open-FDD 5.1.0 registry | 89 |
| `apar` | NIST AHU Performance Assessment Rules | 28 |
| `vpacc` | NIST VAV box Performance Assessment Control Charts | 3 |
| `aircx` | PNNL automated identification of re-tuning measures | 17 |
| `oba` | Rules original to this working group | 17 legacy, to reconcile |

- [ ] Write the scheme into `spec/README.md`; ids are lower case, dot separated, stable.
- [ ] `rules/index.yaml` generated from cards; `rule-inventory.md` is checked against it in CI once
      cards exist.

## C2 — Guideline 36 multi-zone AHU fault conditions

**Depends on:** C0, S1–S5. **Size:** XL. **Milestone:** M1 for FC1, FC4 and one more; M2 for all 15.
Goal: the flagship content. Every fault condition meets the definition of done.

- [ ] Shared lesson material (also used by W5): the AHU schematic and its sensors; the operating
      states and how they are determined; why each equation carries sensor-error and fan-heat terms
      (error propagation, including the root-sum-square form); averaging and alarm delay.
- [ ] One card and notes file per fault condition under `rules/g36.mzvav/fc01` … `fc15`. Parameters
      use the guideline's published SI defaults with `defaultSource` set; the card states where
      Open-FDD's defaults differ and links the `openfdd.*` variant.
- [ ] Math: write LaTeX from the logic tree and check it against upstream's
      `rule_math_a.py` entries. Do not copy the old `latex_generator.py` strings from the stale fork;
      they contain sign and min/max errors (FC2, FC3, FC13).
- [ ] Decide and document, per fault condition, the evaluation stages (S3): averaged inputs, the
      operating-state gate, mode-change suppression and alarm delay.
- [ ] Figures: one base AHU schematic with per-rule highlight data (W4 renders it); timing diagram
      data taken from the worked-example vector.
- [ ] Worked examples from hand-derived vectors; one additional illustrative example per rule from
      the LBNL single-duct AHU dataset where a matching injected fault exists.
- [ ] Restore the energy-recovery rule (old FC16) only as `oba.ahu.erv-effectiveness` under C8; it is
      not a guideline condition and not in Open-FDD today.

Acceptance: all 15 pages pass the definition of done; a reviewer with the guideline confirms each
equation and applicability; `docs/evidence/g36-traceability.md` maps each card to its source
locator. Risks: applicability table unverified until C0 completes.

## C3 — Open-FDD catalog

**Depends on:** C2, F5. **Size:** XL. **Milestone:** M4.
Goal: every upstream rule has a card and a page, clearly attributed, without forking the rules.

- [ ] `scripts/sync_openfdd.py` (F5) generates draft cards into `rules/openfdd/<id>/card.yaml` from
      the registry (ids, roles, parameters, defaults, confirm times, gating) and the math tables.
      Generated fields are marked; hand-written teaching fields live in `notes.md` and are never
      overwritten.
- [ ] Hand-write the logic tree for each rule from the upstream SQL predicate and pandas twin, and
      record any disagreement between the two in `docs/upstream-findings.md`.
- [ ] Work in batches matching the inventory groups: AHU fault conditions (15, as variants of C2),
      other AHU and economizer (21), schedule and runtime (4), VAV and zone (13), fan-coil (9),
      plant (12), sensor validation and control loops (8), SQL-only summaries (6) and the remainder.
- [ ] Carry upstream's own caveats onto the pages: screening rules, known pandas and SQL divergences
      (SV-RATE), rules with high false-positive hours on fault-free data (#1998–#2003), near
      duplicates (ECON-4 and OA-1).
- [ ] For each of the 15 fault-condition variants, a comparison table against the `g36.mzvav` card:
      thresholds, averaging, full-load test, state logic.

Acceptance: 89 cards validate; each page links the upstream SQL file and cookbook entry at the pinned
commit; the differential test (PY3) passes or lists every difference. Risks: upstream churn; cards
record the upstream version they describe.

## C4 — NIST APAR

**Depends on:** C2. **Size:** L. **Milestone:** M5.

- [ ] Cards `apar.r01` … `apar.r28` from NISTIR 6964 Table 3.1, grouped by mode (heating, cooling
      with outdoor air, mechanical cooling at 100 % outdoor air, mechanical cooling at minimum
      outdoor air, unknown, all occupied).
- [ ] A lesson on mode determination and on which rules drop out without a mixed-air sensor.
- [ ] Start from `../ace-s223-explorer/crates/s223-fdd/src/apar/catalog.rs`, which already encodes
      the expressions, modes and required signals; verify each against the NIST report.
- [ ] Cross-reference table: APAR rule to the G36 fault condition with the same physical idea.

Acceptance: 28 pages pass the definition of done; NIST reports are pinned by hash in the register.

## C5 — NIST VPACC

**Depends on:** C2, S4 `cusum`. **Size:** M. **Milestone:** M5.

- [ ] Cards `vpacc.airflow`, `vpacc.zone-temperature`, `vpacc.reheat-differential` from NISTIR 6964
      section 4.
- [ ] A lesson on CUSUM control charts: normalisation, slack `k`, alarm limit `h`, reset when
      unoccupied, skipping the first occupied hour. An interactive CUSUM chart is the worked example.
- [ ] No public VPACC dataset was found; build vectors by hand and illustrate with the LBNL
      fan-powered terminal data.

Acceptance: 3 pages; the CUSUM operator in S4 is exercised by at least two rules.

## C6 — PNNL AIRCx

**Depends on:** C2. **Size:** L. **Milestone:** M5.

- [ ] Cards for the five economizer diagnostics and seven airside diagnostics from PNNL-27338, with
      the report's defaults and flow charts re-expressed as logic trees.
- [ ] Extract the hot-water loop diagnostics (five) and their thresholds from the report; these were
      not extracted during planning.
- [ ] Note where the VOLTTRON agent documentation gives different defaults from the report.
- [ ] A page mapping the five code-required economizer faults (California Title 24 JA6.3, IECC
      C403.5.5) to the rules in every family that detect them. The codes state requirements, not
      algorithms, so they get a mapping page, not rule cards.

Acceptance: 17 pages; the code-requirements page links at least one rule per required fault.

## C7 — Guideline 36 single-zone AHU and fan-coil conditions

**Depends on:** C2, C0. **Size:** M. **Milestone:** M5.

- [ ] `g36.fcu.fc01` … `fc05` from the public Addendum e to Guideline 36-2024 (operating states
      heating, deadband, cooling, other). Note the addendum's own wording slip on FC5 and state the
      physical meaning.
- [ ] `g36.szvav.*`: which conditions apply and with what changes, including the corrections in
      Addendum p to the 2021 edition. Count to be confirmed from the source.

Acceptance: pages pass the definition of done with basis label `public-addendum`.

## C8 — Legacy rules in this repo

**Depends on:** C1. **Size:** M. **Milestone:** M5.
Goal: the 17 existing rules are either reconciled with a sourced rule or kept as clearly labelled
working-group originals.

- [ ] For each legacy rule, decide: `superseded-by` an existing card (for example leaking cooling
      valve and `openfdd.vlv-1`; reheat valve leak and `openfdd.vav-reheat-leak`; mixed-air sensor
      checks and `openfdd.xs-mix`), or keep as `oba.<equipment>.<name>`.
- [ ] Kept rules are converted to SI and role names, given cards and vectors, and labelled with basis
      `oba-original`. Candidates with no sourced equivalent: fan belt slippage, pump cavitation,
      boiler short cycling detail, chiller condenser fouling, cooling tower fan failure.
- [ ] Remove or cite every dollar figure, percentage and the "production-ready" label from the old
      README text and the legacy documents.

Acceptance: `packages/python/.../legacy/` is empty at M5; every legacy rule appears in the inventory
as superseded or as an `oba.*` card.

## C9 — Generic and cross-referenced rules

**Depends on:** C3. **Size:** M. **Milestone:** M5.

- [ ] `rules/crosswalk.yaml`: for each physical fault idea, the cards in each family that address
      it, plus the matching open-control-library fault code. Drives the "variants" section and a
      portal browse-by-fault view.
- [ ] Identify well-known rules with no card in any family (for example chiller kW per ton
      degradation, evaporator and condenser approach, rogue-zone census, optimal-start checks) and
      add them as `oba.*` cards with cited definitions.
- [ ] Do not re-implement the 137 open-control-library rules wholesale; link to them.

## C10 — Fault relationships and alarm rollup content

**Depends on:** C3. **Size:** M. **Milestone:** M5.

- [ ] Turn `docs/legacy/FAULT_ROLLUP_GUIDE.md` and `WATER_AIR_FAULT_INTERCONNECTIONS.md` into a
      sourced lesson on masking, causal chains and suppression. Every reduction percentage and cost
      range is cited or removed.
- [ ] Express relationships as data in cards (`masks`, `maskedBy`, `mayCause`), used by the portal.
- [ ] The rollup code itself (`fault_hierarchy.py`, `fault_rollup.py`) is out of scope for the rule
      library 1.0; decide in F8 whether it becomes a separate package.

## C11 — Review workflow

**Depends on:** C0. **Size:** S. **Milestone:** M2.

- [ ] `docs/rule-review.md`: reviewer steps for moving a card from `draft` to `reviewed`: check each
      equation against the source, recompute the worked example by hand, check defaults and units,
      check that prose is original.
- [ ] `scripts/review_table.py` generates an HTML and CSV review table of all cards, as the sibling
      quiz-review scripts do.
- [ ] Tone check for lesson text following `../ace-s223-explorer/scripts/check-learning-tone.mjs`.

Acceptance: every M2 card has a named reviewer recorded in the card.
