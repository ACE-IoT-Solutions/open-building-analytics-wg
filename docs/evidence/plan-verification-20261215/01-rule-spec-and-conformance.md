# Verification ledger: rule spec and conformance

Audit base: `0dfd9ef6340d0ea1c69e4cb23805e4a1dc438385`, 2026-12-15. [Scope and priorities](README.md).
Original requirements: [01-rule-spec-and-conformance.md](../../plans/01-rule-spec-and-conformance.md). Original checkboxes are unchanged.

Package states apply only to the explicit scope below. A verified native slice does not complete later families.

| Package | State | Concrete evidence | Scope / remaining work |
|---|---|---|---|
| S0 | verified | [Evidence](../../../spec/README.md) | Scope/glossary accepted; current spec 0.4.0 supersedes initial 0.1.0. |
| S1 | verified | [Evidence](../../../spec/rule-card.schema.json) | Schema, FC01 example and rejection checks exist. New family branch reviews remain scoped. |
| S2 | partial | [Evidence](../../../spec/roles/oba-roles.json) | Current qualified roles and pinned validation exist; audit all planned-family bindings and explicit extension process; upstream offers held with outreach. |
| S3 | partial | [Evidence](../../../spec/semantics.md) | Canonical/Source/APAR contracts and native stage evidence exist; define and verify remaining family timing, weather/as-of and procedural semantics without inferring from metadata. |
| S4 | partial | [Evidence](../logic-dimensional-typing.md) | Typed/staged graph and dimensional checks exist; finish named operator/procedural coverage, hand-math comparison and native-family mappings. |
| S5 | verified | [Evidence](../../../spec/vectors.md) | Schemas, two levels, exact series and explicit duration tolerances accepted; all future implementations still need seven independent case kinds. |
| S6 | partial | [Evidence](../lbnl-additional/live-acceptance.md) | Independent canonical/Source/APAR cases and observational crops exist; pinned pandas oracle, basic/inject/edge parity datasets and all-rule mutation/boundary coverage remain incomplete. |
| S7 | partial | [Evidence](../../../conformance/matrix.md) | Seven reports are digest-current at audit base, but unavailable native families remain. Complete broader runners/cases and retain nightly/failure rejection proof. |
| S8 | partial | [Evidence](../../../spec/CHANGELOG.md) | Review/revision machinery exists; draft family source review and spec 1.0 freeze/release remain pending. Matrix verification does not promote card review state. |

## Individual feature ledger

Feature IDs count the original plan checkboxes in source order within each package. Read each alongside its package evidence and remaining scope. `partial` means the feature has unfinished scope; it does not assert that all its artifacts are absent. `verified` remains limited to the recorded corpus/revision and explicit acceptance, never future breadth.

| Feature | State | Original requirement |
|---|---|---|
| S0.1 | verified | `spec/README.md`: scope (rule definition, inputs, evaluation, outputs, vectors), non-goals (data transport, storage, scheduling, alarm routing, root-cause ranking), and a glossary: rule, family, variant, role, binding, parameter, gate, holdoff, confirmation, raw fault, confirmed fault, coverage, status, vector, conformance level. |
| S0.2 | verified | `spec/VERSION` starting at `0.1.0`. |
| S1.1 | verified | Write the schema; keep teaching prose in the card short and move long-form text to `rules/<family>/<id>/notes.md`. |
| S1.2 | verified | `scripts/validate_cards.py` (schema validation, id uniqueness, source ids resolve, every parameter used in `logic` is declared, every role exists in S2). |
| S1.3 | verified | Example card for `g36.mzvav.fc01`, reviewed by the catalog workstream before the schema is called v0. |
| S2.1 | verified | Vendor upstream `roles/openfdd-roles.json` and its schema at the pinned commit into `spec/roles/upstream/` (unchanged, with sha256 in the lock file from F5). |
| S2.2 | partial | `spec/roles/oba-roles.json`: our view over it. For each role: name, quantity kind, canonical SI unit (QUDT identifier), value type, the upstream 223 basis, the Haystack binding, and a Brick class binding that we add (upstream has none; start from the old `open_fdd_to_schemas.csv` mapping in the stale fork and verify each class against a pinned Brick release). |
| S2.3 | partial | Extension process: roles needed by non-Open-FDD families (for example energy recovery temperatures for a restored FC16, VPACC's airflow setpoint) are added under an `oba:` grounding with the same fields, and offered upstream. |
| S2.4 | partial | `spec/units.md`: canonical units; temperature differences in kelvin; positions, speeds and commands as percent 0–100; statuses as 0/1; the display-conversion table the portal uses. Implementations never convert units inside a rule. |
| S2.5 | partial | `scripts/validate_roles.py`: unit identifiers exist, Brick and Haystack terms resolve against pinned ontology files in `spec/ontologies/`. |
| S3.1 | verified | **Input model.** One equipment at a time; rows of `timestamp_utc` plus one column per role; strictly increasing timestamps (define handling of duplicates and out-of-order rows as input errors, not silent fixes). |
| S3.2 | verified | **Missing data.** A null input makes the raw result unknown for that sample unless the rule card states otherwise. Unknown is never counted as fault or as pass. |
| S3.3 | verified | **Elapsed time.** Each sample holds forward to the next sample. A gap longer than `maxGapSeconds` (default 3600) contributes no covered time and breaks any persistence streak. The last sample has no forward interval. |
| S3.4 | partial | **Stages**, each optional and selected per card: `runProof` (equipment proven on by status, else command, above 0.05), `holdoff` (ignore a period after start or mode change), `smoothing` (none, or a trailing time-window mean; needed for G36 averaged values), `predicate` (the rule's raw fault test), `confirmation` (raw fault must hold for an elapsed duration; define whether the whole streak or only the part after confirmation counts, and state it), `coverageFloor` (minimum active coverage before any fault time is reported). |
| S3.5 | verified | **Outputs.** Series: `raw` and `confirmed`, each true, false or null. Summary: `status` (`fault`, `pass`, `not_assessed` with a reason code, `not_applicable`), `faultSeconds`, `coveredSeconds`, `activeSeconds`. |
| S3.6 | verified | **Numerics.** IEEE double; comparisons are exactly those written in the card (strict or non-strict); NaN and infinities are treated as missing. |
| S3.7 | partial | **Batch and streaming.** Define the streaming form as a fold over samples with explicit state, and state that batch and streaming must agree on every vector. This is what lets CDL and Axon streaming implementations be tested against the same cases. |
| S3.8 | partial | **Known alternatives.** Document where Open-FDD (instantaneous values, clock-hour counting), G36 (averaged values, alarm delay) and APAR (mode selection, exponentially weighted averages) differ, so that cards choose stages deliberately. |
| S4.1 | partial | `spec/logic.md` and `spec/logic.schema.json`: a small typed expression tree. Leaves are roles, parameters and constants. Operators: arithmetic, `abs`, `min`, `max`, `sqrt`, comparisons, `and`, `or`, `not`, and `isNull`. |
| S4.2 | partial | Named stateful operators with defined semantics in S3: `countTransitions(window)`, `rollingRange(window)`, `rollingMean(window)`, `rollingStd(window)`, `delta`, `rateOfChange`, `cusum(k, h)`, `startsPerWindow(window)`, `heldFor(duration)`. |
| S4.3 | partial | Rules that do not fit (quantile baselines such as Open-FDD FILTER-LOAD, monthly utility comparisons) set `logic.kind: procedural`, give the algorithm in numbered prose, and are excluded from generated diagrams and from CDL. |
| S4.4 | partial | `scripts/logic_tools.py`: type-check a logic tree against the card's roles and parameters; render it to LaTeX and compare with the hand-written `math.latex` (report, not block); render it to a graph description consumed by the portal's logic diagram (W4). |
| S4.5 | partial | Implementations in each language are hand-written and idiomatic (D6). The logic tree is the reference for reviewers and tools, not a code generator for the six packages. The exception is CDL, where generation from the tree is the plan (CDL2). |
| S5.1 | verified | Write the schemas `spec/vector-case.schema.json` and `spec/vector-expected.schema.json`. |
| S5.2 | verified | Define two conformance levels: **Level 1** compares summaries (required of every language); **Level 2** compares per-sample series (required where the language returns a series; SQL may be Level 1 only for a rule if a per-sample form is impractical, with the reason recorded). |
| S5.3 | verified | Define tolerances: series compare exactly; durations compare within one sample interval or an absolute tolerance stated in the case. |
| S5.4 | verified | Keep vectors small (tens to hundreds of rows) and human-readable; larger datasets go in `conformance/datasets/` and are referenced, not copied per rule. |
| S6.1 | verified | Evidence policy in `spec/vectors.md`: a vector's `basis` is one of `hand-derived` (the arithmetic is shown in `case.json` or `notes.md`), `source-example` (a worked example in a cited public document), or `oracle` (an independent implementation at a pinned version, named). Vectors whose expected values were produced by our own implementation are marked `regression` and do not count toward conformance status. |
| S6.2 | pending | `scripts/vectors/from_openfdd.py`: generate cases for `openfdd.*` cards by running the pinned upstream pandas package as an oracle on inputs we author. Upstream is a development-only dependency installed in an isolated environment. |
| S6.3 | pending | `scripts/vectors/from_parity_dataset.py`: reuse upstream's deterministic generator (`open_fdd/parity/dataset.py`, profiles `basic`, `inject`, `edge`) to build the larger `conformance/datasets/openfdd-parity/` set with upstream's pinned verdicts as expected summaries. |
| S6.4 | partial | `conformance/datasets/lbnl/`: a small curated extract of the LBNL FDD datasets (CC BY 4.0) converted to SI and role names, with a script that reproduces it from the published files and the attribution text. Used for worked examples and for false-positive checks on fault-free data, not as ground truth for rule equations. |
| S6.5 | partial | Mutation check `scripts/vectors/mutants.py`: for each rule, apply small mutations to the reference implementation (flip a comparison, drop a tolerance term, swap min and max) and require that at least one vector fails for each. A surviving mutant means a missing vector. |
| S6.6 | partial | Hand-authored boundary cases reviewed by a second person. |
| S7.1 | verified | `conformance/README.md`: the runner contract. Each language package provides a command that takes `--rules <glob>` and `--out results.json`, discovers vectors under `rules/`, runs them and writes results in `conformance/results.schema.json` (rule id, case id, level, pass or fail, difference detail, implementation version, runtime version). |
| S7.2 | verified | `conformance/build_matrix.py`: merge the six result files with card metadata into `web/public/conformance.json` (rule by language: `verified`, `failing`, `not implemented`, `not expressible` with reason) and a markdown summary for PR comments. |
| S7.3 | partial | CI job `conformance` runs the runners for languages touched by the PR and all of them nightly. |
| S7.4 | verified | A rule's language cell is `verified` only when all non-regression vectors pass at the required level. |
| S8.1 | partial | Card `revision` increments on any change to logic, parameters, defaults or vectors; ids are never reused. |
| S8.2 | partial | Card `status`: `draft` (generated or first written), `reviewed` (content checked against sources by a second person), `verified` (reviewed, and at least two languages pass conformance). The portal shows the status on every rule page. |
| S8.3 | partial | Spec changes follow semantic versioning; `spec/CHANGELOG.md` records them; a breaking change requires regenerating the matrix. |
| S8.4 | pending | Spec 1.0 is frozen at M6, after all six languages have implemented the G36 set. |

No numerical tests, native runners, remote workflows or publication were executed by this documentation audit. Existing receipts remain attributed to their actual authors/revisions.
