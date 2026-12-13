# Independent M1 rule-content audit

Reviewed by Codex agent `/root/sources`, 2026-12-13, independently of the card/vector author.
This records public-source and arithmetic checks. It is not human review or licensed-guideline
approval. The owner accepts Open-FDD as a representative witness; source basis remains explicit.

Scope: `g36.mzvav.fc01`, `g36.mzvav.fc04`, `oba.sensor.flatline`. The notes and cards were
reviewed against the fourteen-item definition in `docs/plans/02-rule-catalog.md`, without treating
a passing evaluator as the source witness. No breadth rule was added.

| Definition item | Current artifact and finding |
| --- | --- |
| 1 Plain description | Each card summary describes observable behavior and avoids asserting a unique failed component. |
| 2 Why it matters | Rule-specific consequences replace generic prose. No numerical savings, costs or diagnostic certainty are claimed. |
| 3 Applicability | Notes list equipment/run proof and distinguish controller intent from physical feedback. FC4 accepts only states1–5; its classifier is supplied by the caller. The latest actual mode change across all served zone groups is a separate required timestamp; missing/future values are unknown. |
| 4 Inputs | Required roles and SI units are tabulated. There are no optional inputs in the slice, and no inferred fallback is implied. Missing evidence is unknown. |
| 5 Math | Corrected symbol tables to match actual LaTeX symbols. FC1 strict pressure/inclusive fan comparison, FC4 strict count comparison and flatline inclusive range comparison match handwritten logic. |
| 6 Diagrams | The portal contains a real AHU context schematic and generated expression graph. Worked-vector timing data distinguishes unknown/raw/confirmed; expanded control-event timelines drive exact interval totals; browser rendering requires integration review. |
| 7 Parameters | Friendly labels and default/range/unit/source tables exist. FC1 pressure25Pa, fan99−5=94%, averaging300s and confirmation1800s; FC4 window3600s/count7/confirmation1800s traced to Addendumu. API bounds are explicitly not standard tuning limits. ModeDelay1800s and TestModeDelay7200s are traced to the same table; test-start−1 and the7200s cap are explicit API choices. |
| 8 Worked example | Recomputed all short worked cases and default-timing cases independently; calculations below. Row-by-row tables are in each notes.md. |
| 9 False positives/limits | Measurement location, moving targets, classifier noise, real mode changes, steady processes, quantization and COV reporting are distinguished. No false proof-of-failure claim. |
| 10 Causes/next checks | Added nextChecks arrays with instrument/binding checks and rule-specific investigations. These require rendering alongside causes. |
| 11 Variants | Added pinned external Open-FDD links and differences in rules/crosswalk.yaml and notes. The external variants are not claimed to be delivered cards. No unreviewed open-control-library mapping is invented. |
| 12 Provenance | Cards record original/public-addendum/open-source bases; LBNL Buildings is a structural/operator witness, not an FC predicate oracle. Source register/checks retain hashes and exact versions. |
| 13 Implementations | Corrected Rust paths from not-implemented to implemented. Current corpus-bound conformance, rather than the path or this audit, decides green cells. R/Axon/CDL remain explicit M1 gaps. |
| 14 Vectors | Per-rule healthy/fault/comparison-boundary/missing-role/gap/gate/irregular cases plus default timing are present and downloadable. Timer cases add exact boundaries, sparse start/expiry, missing/future evidence, preserved history, maximum test duration and unchanged startup/window gates. |

## Independent arithmetic

FC1 short example: pressure200<250−25=225Pa and fan100≥99−5=94%. With smoothing disabled
and confirmation120s, raw starts at0, confirmed at120. The final timestamp180 contributes no
interval; fault[120,180)=60s, covered180s. Its default-timing example has a complete300s window
at300, confirms at2100, ends2400: fault300s and covered2100s.

FC4 short example: transitions every30s. The first complete120s history at120 contains events
30,60,90,120: four>two. After60s confirmation, fault starts180 and ends270: fault90s and
covered150s. Default history3600s contains twelve300s transitions; seven is exceeded. Confirmation
at5400 and end6000 give fault600s and covered2400s. Events exactly on the left window edge
are excluded, and a first observation is not a transition.

Flatline short example: all held values10 yield range0≤0 after a complete120s window. Confirmation60s
starts fault180; end300 gives fault120s and covered180s. Default window300s and confirmation300s
start fault600; end750 gives fault150s and covered450s. A new current reading has zero elapsed
weight until the following observation.

## Upstream comparison witnesses

Read the pinned registry, math metadata and PostgreSQL FC1/FC4 bodies at commit
16b34032255f76fc4ff527c094c1b63f6f7085bd. FC1 uses current pressure,29.8608Pa allowance,
100−13=87% fan boundary and300s default confirmation. FC4 groups by clock hour and counts entries
into each derived running state; maximum per-state count>5 differs from this card's total trailing
transition count>7. Its confirmation defaults3600s. The normalized flatline card cannot inherit a
physical temperature tolerance from upstream SV-FLATLINE; upstream's default window3600s and
0.055556degC temperature tolerance are comparison data only.

## Gates still requiring current evidence

This content pass does not establish page deployment, browser behavior, accessibility, the final conformance digest or complete browser
acceptance. The M1 gate must be rerun after source/card/
timer integration. An LBNL measured-data illustration is a later C2 catalog deliverable; the
synthetic worked cases are deliberately not represented as measured observations.

## Independent timer follow-up

Read Addendumu amended§5.16.14.11(b),§5.16.14.14 and§5.16.14.15 plus the timer defaults
in Table5.16.14.7. Zone-group operating mode is distinct from the AHU state classifier. The
public source supports suspension after any served group's mode change and temporary removal
of mode/confirmation delays; the native API aggregates group changes with max and caps test
duration at7200s. Exact synthetic-event interval semantics are explicit OBA conventions.

Hand recomputation: a test active0..90 with normal confirmation180 and observations0,300
contributes90s fault, not300; expiry90 restores an insufficient normal streak until the next
observation. A test beginning60 and ending180 contributes120s fault in the analogous300s interval.
A group change−60 with180s suppression expires120 and permits180s fault through observation300
when confirmation is zero. No timer event can recover an original observation gap4000s when
maxGap3600. Future mode evidence at original0 remains missing through its entire held interval;
a test starting120 cannot rehabilitate a future timestamp60 before the next real observation300.
The default two-hour test expires exactly7200, with a recent change7100 causing suppression
thereafter. These are checked by independently authored shared vectors and nine native audit tests.

The first follow-up run passed62/62 native and actual compiled-WASM vectors. Results are tied to
a changing corpus, so the final matrix must use the regenerated report after the last edits rather
than treating this historical count as a current release gate.
