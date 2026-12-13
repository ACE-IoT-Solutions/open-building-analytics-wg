# 01 — Rule specification and conformance

Workstream S. Defines what a rule is, independent of language, and how any implementation proves it
computes the same thing. Everything else depends on this. Roadmap: [README.md](README.md).

| # | Package | Depends on | Size | Milestone |
|---|---|---|---|---|
| S0 | Spec scope and vocabulary | F1 | S | M0 |
| S1 | Rule card schema | S0 | M | M0 |
| S2 | Roles, units and bindings | S1 | M | M0 |
| S3 | Evaluation semantics | S1 | L | M0 draft, M1 final |
| S4 | Logic model | S3 | L | M1 |
| S5 | Golden vector format | S3 | M | M1 |
| S6 | Vector authoring and oracles | S5 | L | M1, then per rule |
| S7 | Conformance runner and matrix | S5 | M | M1 |
| S8 | Versioning and review states | S1 | S | M1 |

## Why the old interface is not enough

The README's `run_analysis(data_df, params, output_col)` returns a 0/1 column. Reviewing Open-FDD
5.x, `s223-fdd` and the published sources shows what a portable definition must also state:

- **Three outcomes, not two.** A sample can be fault, not fault, or unknown (missing input, data gap,
  equipment off, mode just changed). Upstream reports skipped equipment as not assessed, never as a
  pass.
- **Applicability.** Most rules apply only in some operating states and only when the equipment is
  proven running.
- **Time.** Persistence is defined in elapsed time, not sample counts, and must survive irregular
  sampling and gaps.
- **Units and roles.** A threshold means nothing without the unit and the signal it applies to.
- **Summary outputs.** SQL implementations naturally return fault hours per equipment, not a series.

The Python package keeps `run_analysis` and `generate_sample_config` as a thin compatibility layer
(PY4), generated from the card.

## S0 — Spec scope and vocabulary

**Depends on:** F1. **Size:** S. **Milestone:** M0.
Goal: one page that fixes terms before schema work starts.

- [ ] `spec/README.md`: scope (rule definition, inputs, evaluation, outputs, vectors), non-goals
      (data transport, storage, scheduling, alarm routing, root-cause ranking), and a glossary: rule,
      family, variant, role, binding, parameter, gate, holdoff, confirmation, raw fault, confirmed
      fault, coverage, status, vector, conformance level.
- [ ] `spec/VERSION` starting at `0.1.0`.

Acceptance: terms used in S1–S7 are defined here and nowhere else.

## S1 — Rule card schema

**Depends on:** S0. **Size:** M. **Milestone:** M0.
Goal: `spec/rule-card.schema.json` (JSON Schema 2020-12) and one worked example card.

Card fields (authored as YAML at `rules/<family>/<id>/card.yaml`):

| Group | Fields |
|---|---|
| Identity | `id` (for example `g36.mzvav.fc01`), `family`, `title`, `revision`, `status`, `specVersion` |
| Provenance | `sources[]` (id from `spec/sources.json`, locator, basis label), `derivedFrom`, `variants[]`, `licenceNote` |
| Scope | `equipment[]`, `category` (sensor, actuator, control, schedule, performance), `applicability` (operating states, required gates) |
| Inputs | `roles.required[]`, `roles.optional[]`, each with quantity kind and unit |
| Parameters | name, label, description, unit, default, min, max, `defaultSource` (which document the default comes from) |
| Logic | `logic` (S4), `math.latex`, `math.symbols[]` |
| Evaluation | `pipeline` stages chosen from S3 (gate, holdoff, smoothing, confirmation, coverage floor) with their constants |
| Outputs | series outputs and summary outputs with units |
| Teaching | `summary`, `whyItMatters`, `likelyCauses[]`, `falsePositiveNotes[]`, `figures[]`, `workedExample` (a vector id) |
| Implementations | per language: path, status, notes, `expressible` flag and reason for CDL |

- [ ] Write the schema; keep teaching prose in the card short and move long-form text to
      `rules/<family>/<id>/notes.md`.
- [ ] `scripts/validate_cards.py` (schema validation, id uniqueness, source ids resolve, every
      parameter used in `logic` is declared, every role exists in S2).
- [ ] Example card for `g36.mzvav.fc01`, reviewed by the catalog workstream before the schema is
      called v0.

Acceptance: the example card validates; removing any required field fails with a message naming the
field. Risks: over-design; the schema is revised after M1.

## S2 — Roles, units and bindings

**Depends on:** S1. **Size:** M. **Milestone:** M0.
Goal: one name per signal, with bindings to the ontologies people actually use.

- [ ] Vendor upstream `roles/openfdd-roles.json` and its schema at the pinned commit into
      `spec/roles/upstream/` (unchanged, with sha256 in the lock file from F5).
- [ ] `spec/roles/oba-roles.json`: our view over it. For each role: name, quantity kind, canonical SI
      unit (QUDT identifier), value type, the upstream 223 basis, the Haystack binding, and a Brick
      class binding that we add (upstream has none; start from the old
      `open_fdd_to_schemas.csv` mapping in the stale fork and verify each class against a pinned
      Brick release).
- [ ] Extension process: roles needed by non-Open-FDD families (for example energy recovery
      temperatures for a restored FC16, VPACC's airflow setpoint) are added under an `oba:` grounding
      with the same fields, and offered upstream.
- [ ] `spec/units.md`: canonical units; temperature differences in kelvin; positions, speeds and
      commands as percent 0–100; statuses as 0/1; the display-conversion table the portal uses.
      Implementations never convert units inside a rule.
- [ ] `scripts/validate_roles.py`: unit identifiers exist, Brick and Haystack terms resolve against
      pinned ontology files in `spec/ontologies/`.

Acceptance: every role used by the M1 slice cards has SI unit, Haystack and Brick bindings that pass
validation. Risks: Brick has no class for some 223-derived roles; record `null` with a reason
instead of forcing a near match.

## S3 — Evaluation semantics

**Depends on:** S1. **Size:** L. **Milestone:** M0 draft, final after M1.
Goal: `spec/semantics.md`, precise enough that two people implement it independently and agree on
the vectors.

Sections to write, each with a small numeric example:

- [ ] **Input model.** One equipment at a time; rows of `timestamp_utc` plus one column per role;
      strictly increasing timestamps (define handling of duplicates and out-of-order rows as input
      errors, not silent fixes).
- [ ] **Missing data.** A null input makes the raw result unknown for that sample unless the rule
      card states otherwise. Unknown is never counted as fault or as pass.
- [ ] **Elapsed time.** Each sample holds forward to the next sample. A gap longer than
      `maxGapSeconds` (default 3600) contributes no covered time and breaks any persistence streak.
      The last sample has no forward interval.
- [ ] **Stages**, each optional and selected per card:
      `runProof` (equipment proven on by status, else command, above 0.05),
      `holdoff` (ignore a period after start or mode change),
      `smoothing` (none, or a trailing time-window mean; needed for G36 averaged values),
      `predicate` (the rule's raw fault test),
      `confirmation` (raw fault must hold for an elapsed duration; define whether the whole streak or
      only the part after confirmation counts, and state it),
      `coverageFloor` (minimum active coverage before any fault time is reported).
- [ ] **Outputs.** Series: `raw` and `confirmed`, each true, false or null. Summary: `status`
      (`fault`, `pass`, `not_assessed` with a reason code, `not_applicable`), `faultSeconds`,
      `coveredSeconds`, `activeSeconds`.
- [ ] **Numerics.** IEEE double; comparisons are exactly those written in the card (strict or
      non-strict); NaN and infinities are treated as missing.
- [ ] **Batch and streaming.** Define the streaming form as a fold over samples with explicit state,
      and state that batch and streaming must agree on every vector. This is what lets CDL and Axon
      streaming implementations be tested against the same cases.
- [ ] **Known alternatives.** Document where Open-FDD (instantaneous values, clock-hour counting),
      G36 (averaged values, alarm delay) and APAR (mode selection, exponentially weighted averages)
      differ, so that cards choose stages deliberately.

Acceptance: the M1 slice is implemented in Python and Rust by different people from this document
alone and both pass the same vectors; every ambiguity found is fixed here, not in code. Risks:
upstream null semantics are unsettled (#1951, #2008); we fix ours and record the difference.

## S4 — Logic model

**Depends on:** S3. **Size:** L. **Milestone:** M1.
Goal: a machine-readable form of each rule's predicate that drives diagrams, parameter checks and
CDL generation, without pretending to be a full programming language.

- [ ] `spec/logic.md` and `spec/logic.schema.json`: a small typed expression tree. Leaves are roles,
      parameters and constants. Operators: arithmetic, `abs`, `min`, `max`, `sqrt`, comparisons,
      `and`, `or`, `not`, and `isNull`.
- [ ] Named stateful operators with defined semantics in S3: `countTransitions(window)`,
      `rollingRange(window)`, `rollingMean(window)`, `rollingStd(window)`, `delta`, `rateOfChange`,
      `cusum(k, h)`, `startsPerWindow(window)`, `heldFor(duration)`.
- [ ] Rules that do not fit (quantile baselines such as Open-FDD FILTER-LOAD, monthly utility
      comparisons) set `logic.kind: procedural`, give the algorithm in numbered prose, and are
      excluded from generated diagrams and from CDL.
- [ ] `scripts/logic_tools.py`: type-check a logic tree against the card's roles and parameters;
      render it to LaTeX and compare with the hand-written `math.latex` (report, not block); render
      it to a graph description consumed by the portal's logic diagram (W4).
- [ ] Implementations in each language are hand-written and idiomatic (D6). The logic tree is the
      reference for reviewers and tools, not a code generator for the six packages. The exception is
      CDL, where generation from the tree is the plan (CDL2).

Acceptance: all 15 G36 AHU cards and the M1 sensor rule are expressible; at least one procedural
rule is documented as such. Risks: scope creep toward a general expression language; new operators
need a second rule that uses them.

## S5 — Golden vector format

**Depends on:** S3. **Size:** M. **Milestone:** M1.
Goal: `spec/vectors.md` and schemas; language-neutral cases any runner can consume.

Layout: `rules/<family>/<id>/vectors/<case>/` containing

- `input.csv` — `timestamp_utc` (ISO 8601, UTC) and one column per role; empty cell means null.
- `case.json` — `id`, `title`, `kind`, `params` (overrides), `pollSeconds` if regular, `basis` (how
  the expected values were derived), `tolerance`.
- `expected.json` — per-sample `raw` and `confirmed` arrays (true, false, null) and the summary.

Minimum set per rule (`kind`): `healthy`, `fault`, `boundary` (inputs exactly at each threshold, one
case per comparison), `missing` (null in each required role), `gap` (a gap that breaks
confirmation), `gate_off` (equipment off or wrong operating state), `irregular` (uneven sampling).

- [ ] Write the schemas `spec/vector-case.schema.json` and `spec/vector-expected.schema.json`.
- [ ] Define two conformance levels: **Level 1** compares summaries (required of every language);
      **Level 2** compares per-sample series (required where the language returns a series; SQL may
      be Level 1 only for a rule if a per-sample form is impractical, with the reason recorded).
- [ ] Define tolerances: series compare exactly; durations compare within one sample interval or an
      absolute tolerance stated in the case.
- [ ] Keep vectors small (tens to hundreds of rows) and human-readable; larger datasets go in
      `conformance/datasets/` and are referenced, not copied per rule.

Acceptance: the format expresses every case kind for the M1 slice rules; a vector is readable
without tooling.

## S6 — Vector authoring and oracles

**Depends on:** S5. **Size:** L. **Milestone:** M1 for the slice, then per rule.
Goal: expected values that are trustworthy because they do not come from the code under test.

- [ ] Evidence policy in `spec/vectors.md`: a vector's `basis` is one of `hand-derived` (the
      arithmetic is shown in `case.json` or `notes.md`), `source-example` (a worked example in a cited
      public document), or `oracle` (an independent implementation at a pinned version, named).
      Vectors whose expected values were produced by our own implementation are marked `regression`
      and do not count toward conformance status.
- [ ] `scripts/vectors/from_openfdd.py`: generate cases for `openfdd.*` cards by running the pinned
      upstream pandas package as an oracle on inputs we author. Upstream is a development-only
      dependency installed in an isolated environment.
- [ ] `scripts/vectors/from_parity_dataset.py`: reuse upstream's deterministic generator
      (`open_fdd/parity/dataset.py`, profiles `basic`, `inject`, `edge`) to build the larger
      `conformance/datasets/openfdd-parity/` set with upstream's pinned verdicts as expected
      summaries.
- [ ] `conformance/datasets/lbnl/`: a small curated extract of the LBNL FDD datasets (CC BY 4.0)
      converted to SI and role names, with a script that reproduces it from the published files and
      the attribution text. Used for worked examples and for false-positive checks on fault-free
      data, not as ground truth for rule equations.
- [ ] Mutation check `scripts/vectors/mutants.py`: for each rule, apply small mutations to the
      reference implementation (flip a comparison, drop a tolerance term, swap min and max) and
      require that at least one vector fails for each. A surviving mutant means a missing vector.
- [ ] Hand-authored boundary cases reviewed by a second person.

Acceptance: for each M1 rule, every vector has a non-`regression` basis, and the mutation check
kills every mutant. Risks: an oracle can be wrong; where our hand derivation and the oracle
disagree, the disagreement is recorded in `docs/upstream-findings.md` and the card states which
behaviour it specifies.

## S7 — Conformance runner and matrix

**Depends on:** S5. **Size:** M. **Milestone:** M1.
Goal: one command per language that produces a comparable result file, and one published matrix.

- [ ] `conformance/README.md`: the runner contract. Each language package provides a command that
      takes `--rules <glob>` and `--out results.json`, discovers vectors under `rules/`, runs them
      and writes results in `conformance/results.schema.json` (rule id, case id, level, pass or fail,
      difference detail, implementation version, runtime version).
- [ ] `conformance/build_matrix.py`: merge the six result files with card metadata into
      `web/public/conformance.json` (rule by language: `verified`, `failing`, `not implemented`,
      `not expressible` with reason) and a markdown summary for PR comments.
- [ ] CI job `conformance` runs the runners for languages touched by the PR and all of them nightly.
- [ ] A rule's language cell is `verified` only when all non-regression vectors pass at the required
      level.

Acceptance: at M1 the matrix shows Python, Rust and SQL verified on three rules and the other three
languages as not implemented; breaking a comparison in any one implementation turns exactly its
cells red. Risks: runner drift between languages; the results schema is validated in CI.

## S8 — Versioning and review states

**Depends on:** S1. **Size:** S. **Milestone:** M1.

- [ ] Card `revision` increments on any change to logic, parameters, defaults or vectors; ids are
      never reused.
- [ ] Card `status`: `draft` (generated or first written), `reviewed` (content checked against
      sources by a second person), `verified` (reviewed, and at least two languages pass conformance).
      The portal shows the status on every rule page.
- [ ] Spec changes follow semantic versioning; `spec/CHANGELOG.md` records them; a breaking change
      requires regenerating the matrix.
- [ ] Spec 1.0 is frozen at M6, after all six languages have implemented the G36 set.

Acceptance: the portal and the matrix both read status and revision from the card with no second
source of truth.
