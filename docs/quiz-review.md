# Static question review

Bank 1 · schema 1.0.0 · 28 questions

Original CC BY 4.0 review material. Keys and rationales are for editorial review; no learner results, scoring flow, receiver or analytics are implemented.

Meaningful question changes increment its revision; a changed bank increments bankVersion. Authored status is not an independent review claim.

The owner has deferred quiz expansion. Required coverage remains the existing fourteen lesson IDs declared in coverageLessonIds; newly registered lessons do not acquire quiz obligations. All existing questions and references remain validated.

| ID / revision | Lesson section | Key | Status |
|---|---|---|---|
| screening-condition / 1 | screening / screening-evidence | A | authored |
| screening-unknown / 1 | screening / screening-unknown | B | authored |
| ahu-command / 1 | air-handler / air-handler-points | C | authored |
| ahu-state / 1 | air-handler / air-handler-states | D | authored |
| anatomy-allowance / 1 | rule-anatomy / rule-anatomy-comparison | A | authored |
| anatomy-confirmation / 1 | rule-anatomy / rule-anatomy-stages | B | authored |
| error-rss / 1 | sensor-error / sensor-error-rss | C | authored |
| error-path-sign / 1 | sensor-error / sensor-error-path | D | authored |
| system-applicability / 1 | g36-system / g36-system-map | A | authored |
| system-relationships / 1 | g36-system / g36-system-investigation | B | authored |
| time-held-weights / 1 | time / time-measurements | C | authored |
| time-current-null / 1 | time / time-measurements | D | authored |
| economizer-ratio / 1 | economizers / economizers-mixing | A | authored |
| economizer-prerequisite / 1 | economizers / economizers-eligibility | B | authored |
| terminal-chart / 1 | terminal-units / terminal-units-loop | C | authored |
| terminal-transfer / 1 | terminal-units / terminal-units-transfer | D | authored |
| plant-temperature / 1 | plants / plants-loops | A | authored |
| plant-demo / 1 | plants / plants-transfer | B | authored |
| sensor-flatness / 1 | sensor-validation / sensor-validation-questions | C | authored |
| sensor-capabilities / 1 | sensor-validation / sensor-validation-demo | D | authored |
| binding-identity / 1 | data-bindings / data-bindings-scope | A | authored |
| binding-stations / 1 | data-bindings / data-bindings-scope | B | authored |
| alarm-raw-confirmed / 1 | alarm-fatigue / alarm-fatigue-demo | C | authored |
| alarm-cause / 1 | alarm-fatigue / alarm-fatigue-evidence | D | authored |
| languages-browser / 1 | six-languages / six-languages-contract | A | authored |
| languages-evidence / 1 | six-languages / six-languages-evidence | B | authored |
| quality-precision / 1 | tuning-quality / tuning-quality-counts | C | authored |
| quality-recall / 1 | tuning-quality / tuning-quality-counts | D | authored |

## screening-condition · revision 1

A native pressure finding is confirmed. Which conclusion does the rule alone support?

A. The observed condition warrants a focused investigation.
B. The fan must be replaced.
C. The pressure sensor is correctly calibrated.
D. The installation complies with every applicable standard.

Key: A. The rule reports a stated combination of evidence. Several physical or data causes can produce it; field checks establish the cause.

Lesson: [screening / screening-evidence](../web/src/data/lessons/screening.json).
Sources: oba-original — Original lesson screening, section screening-evidence; canonical reference behavior.

## screening-unknown · revision 1

In the canonical example, a required measurement is missing. How should that interval be interpreted?

A. As a measured zero.
B. As unavailable evidence, distinct from a healthy assessed result.
C. As proof the equipment was off.
D. As a confirmed fault whenever an earlier row was true.

Key: B. Missing evidence cannot establish healthy operation or proven fan-off. The native series and summary preserve assessment limits.

Lesson: [screening / screening-unknown](../web/src/data/lessons/screening.json).
Sources: oba-original — Original lesson screening, section screening-unknown; canonical reference behavior.

## ahu-command · revision 1

A fan speed command is 100%. What additional evidence is needed before treating the fan as proven running?

A. Only the equipment display name.
B. Only a diagnostic state label.
C. The explicitly bound run-proof evidence and its policy.
D. A second copy of the same command value.

Key: C. Command and operating proof have different roles. The binding and proof policy must be explicit; a command is not automatically physical feedback.

Lesson: [air-handler / air-handler-points](../web/src/data/lessons/air-handler.json).
Sources: oba-original — Original lesson air-handler, section air-handler-points; canonical reference behavior.

## ahu-state · revision 1

Why does a supplied diagnostic AHU state need a declared classification contract?

A. It must be inferred from any single temperature.
B. It replaces the need for fan proof.
C. It is always the same as the served zone-group mode.
D. It identifies a commanded diagnostic configuration, distinct from those other signals.

Key: D. Diagnostic state, run proof and zone-group operating mode describe different evidence. A supplied or derived state must follow its declared binding contract.

Lesson: [air-handler / air-handler-states](../web/src/data/lessons/air-handler.json).
Sources: oba-original — Original lesson air-handler, section air-handler-states; canonical reference behavior.

## anatomy-allowance · revision 1

A strict pressure comparison uses target 500 Pa and allowance 25 Pa. Is 470 Pa below the adjusted bound?

A. Yes: the adjusted bound is 475 Pa.
B. No: the adjusted bound is 525 Pa.
C. Only if the allowance is dimensionless.
D. The comparison alone proves a sustained confirmed fault.

Key: A. 500−25=475 Pa and 470<475. Fan and timing stages still determine whether the full rule can assess and confirm the condition.

Lesson: [rule-anatomy / rule-anatomy-comparison](../web/src/data/lessons/rule-anatomy.json).
Sources: oba-original — Original lesson rule-anatomy, section rule-anatomy-comparison; canonical reference behavior.

## anatomy-confirmation · revision 1

During an uninterrupted eligible true condition, confirmation has not yet elapsed. Which canonical series combination is possible?

A. Raw false, confirmed true.
B. Raw true, confirmed false.
C. Raw unknown, confirmed true.
D. Raw false always means confirmation is accumulating.

Key: B. The comparison can hold before its duration qualifies for confirmation. Raw and confirmed have separate meanings.

Lesson: [rule-anatomy / rule-anatomy-stages](../web/src/data/lessons/rule-anatomy.json).
Sources: oba-original — Original lesson rule-anatomy, section rule-anatomy-stages; canonical reference behavior.

## error-rss · revision 1

Two illustrative comparison allowances are 3 K and 4 K. What is their root-sum-square?

A. 1 K.
B. 7 K.
C. 5 K.
D. 25 K.

Key: C. √(3²+4²)=√25=5 K. The arithmetic does not by itself establish a statistical confidence level.

Lesson: [sensor-error / sensor-error-rss](../web/src/data/lessons/sensor-error.json).
Sources: oba-original — Original lesson sensor-error, section sensor-error-rss; canonical reference behavior.

## error-path-sign · revision 1

What does the canonical later-addendum inactive cooling-coil card do with qualified included fan rise?

A. Always adds it to every temperature pair.
B. Infers it automatically from MAT and SAT point names.
C. Replaces the signed temperature difference with an absolute value.
D. Subtracts it on the right-hand side, while the inactive heating-coil card adds it.

Key: D. The cards retain the published signed distinctions. Included rise requires a documented sensing path; the station-pair default is a separately labeled commissioning example.

Lesson: [sensor-error / sensor-error-path](../web/src/data/lessons/sensor-error.json).
Sources: g36-2021-p — Public addendum p, Table5.16.14.8 FC14/FC15 signed fan terms; canonical station-path qualification.

## system-applicability · revision 1

How should state applicability affect the questions an investigator asks?

A. Use each card’s declared state membership; do not assume every condition applies in every state.
B. Treat any known state as permission for every predicate.
C. Replace all states with a single fan-command threshold.
D. Assume unsupported states are sensor failures.

Key: A. The generated state map is a reading aid for explicit card applicability. It is not a new state classifier or a substitute for run proof.

Lesson: [g36-system / g36-system-map](../web/src/data/lessons/g36-system.json).
Sources: oba-original — Original lesson g36-system, section g36-system-map; canonical reference behavior.

## system-relationships · revision 1

Two related findings overlap in time. What is the defensible next step?

A. Automatically delete one as redundant.
B. Inspect shared evidence and alternative causes before grouping them.
C. Declare that the earlier finding caused the later one.
D. Treat matching timestamps as a proof of identical physical cause.

Key: B. Related findings guide investigation; shared timing alone does not establish a causal diagnosis.

Lesson: [g36-system / g36-system-investigation](../web/src/data/lessons/g36-system.json).
Sources: oba-original — Original lesson g36-system, section g36-system-investigation; canonical reference behavior.

## time-held-weights · revision 1

For allowed gaps at times 0, 60 and 180 seconds, what durations do the three original observations contribute?

A. 60, 60 and 60 seconds.
B. 180, 180 and 180 seconds.
C. 60, 120 and 0 seconds.
D. 0, 60 and 180 seconds.

Key: C. Values hold forward to the next eligible endpoint. The last observation has no later interval, so it contributes no duration.

Lesson: [time / time-measurements](../web/src/data/lessons/time.json).
Sources: oba-original — Original lesson time, section time-measurements; canonical reference behavior.

## time-current-null · revision 1

For an independent per-role window, can a current null coexist with a known past average at the same endpoint?

A. No: current and past values are identical concepts.
B. Yes, and that always permits a healthy assessed result.
C. Yes, and the current null must be converted to zero.
D. Yes, but the required-current-input policy still makes the rule unassessed.

Key: D. The past complete window can remain known at that endpoint. The rule still needs the current required input; its following held interval creates a hole.

Lesson: [time / time-measurements](../web/src/data/lessons/time.json).
Sources: oba-original — Original lesson time, section time-measurements; canonical reference behavior.

## economizer-ratio · revision 1

Under the stated ideal mixing assumptions, return 22 °C, outdoor 12 °C and mixed 20 °C imply what outdoor fraction?

A. 20%.
B. 10%.
C. 80%.
D. 200%.

Key: A. (22−20)/(22−12)=2/10=20%. This diagnostic estimate still needs qualified temperatures and mixing assumptions.

Lesson: [economizers / economizers-mixing](../web/src/data/lessons/economizers.json).
Sources: oba-original — Original lesson economizers, section economizers-mixing; canonical reference behavior.

## economizer-prerequisite · revision 1

In canonical FC6, the averaged return/outdoor separation is below 6 K. What does this imply?

A. The thermal comparison is assessed healthy.
B. The input prerequisite fails, so raw is unknown and that interval is uncovered.
C. The estimated fraction must be clamped to zero.
D. Commissioning mode can bypass the separation prerequisite.

Key: B. Insufficient separation makes the thermal estimate unsuitable for this assessment. Independent measurement banks can continue, but confirmation resets.

Lesson: [economizers / economizers-eligibility](../web/src/data/lessons/economizers.json).
Sources: oba-original — Original lesson economizers, section economizers-eligibility; canonical reference behavior.

## terminal-chart · revision 1

What does the terminal lesson’s fixed-band figure implement?

A. The full published VPACC CUSUM algorithm.
B. A statistically fitted site-specific control limit.
C. An original illustration of process error and a declared band.
D. A commissioned terminal airflow diagnosis.

Key: C. The displayed band and five values are illustrative. VPACC uses statistical control-chart methods; no fitted VPACC kernel is claimed here.

Lesson: [terminal-units / terminal-units-loop](../web/src/data/lessons/terminal-units.json).
Sources: nistir-6964 — §4.1.1 Control Charts; §4.1.3 CUSUM; original figure explicitly separate.

## terminal-transfer · revision 1

What runs when the terminal lesson’s live example opens?

A. A zone thermal model fitted to field data.
B. A native VPACC terminal controller.
C. An automatic damper-fault causal classifier.
D. The existing native scalar flatline rule as a transfer exercise.

Key: D. The demo teaches evidence and history handling. It does not implement terminal-specific diagnostics or qualify a terminal binding.

Lesson: [terminal-units / terminal-units-transfer](../web/src/data/lessons/terminal-units.json).
Sources: oba-original — Original lesson terminal-units, section terminal-units-transfer; canonical reference behavior.

## plant-temperature · revision 1

An illustrative chilled-water return is 12 °C and supply is 6 °C. What can the temperature pair alone establish?

A. A 6 K difference, without enough information to establish cooling power.
B. A cooling power of 6 W.
C. A chiller coefficient of performance of 2.
D. The condenser-water flow rate.

Key: A. Power also needs qualified synchronized flow, fluid properties and a sign convention. A temperature difference alone is not a plant-performance assessment.

Lesson: [plants / plants-loops](../web/src/data/lessons/plants.json).
Sources: oba-original — Original lesson plants, section plants-loops; canonical reference behavior.

## plant-demo · revision 1

Which claim is supported by the plant lesson’s live demo?

A. It diagnoses tower approach faults.
B. It transfers the existing native flatline sensor exercise; it is not a plant fault kernel.
C. It validates boiler efficiency from one scalar.
D. It reproduces the Buildings plant simulation numerically.

Key: B. The Buildings examples supply physical context only. The available scalar demo is explicitly not a chiller, boiler, tower or pump diagnosis.

Lesson: [plants / plants-transfer](../web/src/data/lessons/plants.json).
Sources: oba-original — Original lesson plants, section plants-transfer; canonical reference behavior.

## sensor-flatness · revision 1

Four timestamped observations all equal 10. What is the justified interpretation?

A. The physical device has certainly failed.
B. Fresh timestamps prove independent new measurements.
C. The recorded range is zero; stable conditions, quantization or cached values remain alternatives.
D. The measurement must be replaced with zero.

Key: C. Flatness is a screening observation, not a causal proof. A controlled change or independent measurement can help distinguish alternatives.

Lesson: [sensor-validation / sensor-validation-questions](../web/src/data/lessons/sensor-validation.json).
Sources: oba-original — Original lesson sensor-validation, section sensor-validation-questions; canonical reference behavior.

## sensor-capabilities · revision 1

Which generic sensor capability is actually exercised by this lesson?

A. A drift classifier.
B. A spike classifier.
C. A stale-update classifier.
D. The native flatline rule with its documented window and gaps.

Key: D. Range, spike, drift and stale-update questions are explained as different needs; this demo claims only the implemented flatline rule.

Lesson: [sensor-validation / sensor-validation-demo](../web/src/data/lessons/sensor-validation.json).
Sources: oba-original — Original lesson sensor-validation, section sensor-validation-demo; canonical reference behavior.

## binding-identity · revision 1

Two point display names look similar. What establishes that one meets a rule’s role?

A. An explicit qualified binding with equipment scope, units and provenance.
B. Text similarity by itself.
C. A successful column-presence filter by itself.
D. An ontology class match regardless of physical station.

Key: A. Declared columns and semantic labels are useful clues. They do not establish the complete physical and data-quality binding.

Lesson: [data-bindings / data-bindings-scope](../web/src/data/lessons/data-bindings.json).
Sources: oba-original — Original lesson data-bindings, section data-bindings-scope; canonical reference behavior.

## binding-stations · revision 1

Can ordinary MAT and SAT points automatically satisfy FC14’s dedicated cooling-coil references?

A. Yes, if their labels contain “temperature”.
B. No; the actual target-coil stations and included thermal path require qualification.
C. Yes, because every supply fan is outside every coil pair.
D. No, because dedicated references must always be exact ontology ports.

Key: B. The OBA reference roles honestly avoid exact-port claims. Physical placement and included fan heat must be documented rather than silently inferred.

Lesson: [data-bindings / data-bindings-scope](../web/src/data/lessons/data-bindings.json).
Sources: oba-original — Original lesson data-bindings, section data-bindings-scope; canonical reference behavior.

## alarm-raw-confirmed · revision 1

In the canonical native example, raw is true but confirmed is false. What can that mean?

A. The comparison was assessed and did not hold.
B. A required measurement is necessarily missing.
C. The comparison holds, but its confirmation duration has not yet elapsed.
D. The result belongs to an incompatible source profile.

Key: C. Confirmed false can coexist with raw true while persistence accumulates. It is different from a raw false comparison or an unknown assessment.

Lesson: [alarm-fatigue / alarm-fatigue-demo](../web/src/data/lessons/alarm-fatigue.json).
Sources: oba-original — Original lesson alarm-fatigue, section alarm-fatigue-demo; canonical reference behavior.

## alarm-cause · revision 1

What should accompany an operator’s grouping of overlapping findings?

A. Deletion of the original evidence.
B. A claim that timestamp coincidence establishes causality.
C. Automatic work-order creation by this portal.
D. The retained individual findings and an auditable rationale for the grouping.

Key: D. Grouping is an investigation hypothesis. This portal does not infer causal chains, automatically mask dependent alarms or create work orders.

Lesson: [alarm-fatigue / alarm-fatigue-evidence](../web/src/data/lessons/alarm-fatigue.json).
Sources: oba-original — Original lesson alarm-fatigue, section alarm-fatigue-evidence; canonical reference behavior.

## languages-browser · revision 1

Which component evaluates a live rule demo in this portal?

A. The native Rust WASM worker.
B. A duplicate TypeScript fault predicate.
C. A static HTML answer key.
D. A browser query to every database implementation.

Key: A. TypeScript presents data and diagnostics. Native Rust evaluates the demo; other targets have independent native runners.

Lesson: [six-languages / six-languages-contract](../web/src/data/lessons/six-languages.json).
Sources: oba-original — Original lesson six-languages, section six-languages-contract; canonical reference behavior.

## languages-evidence · revision 1

Which evidence supports current cross-language availability?

A. An old passing badge regardless of changed sources.
B. Declared capabilities plus fresh reports tied to the current corpus and implementation sources.
C. Matching instantaneous formulas without time semantics.
D. The assumption that every target implements every profile.

Key: B. The generated matrix separates current evidence, gaps and execution limits. One live Rust demo cannot certify five other targets.

Lesson: [six-languages / six-languages-evidence](../web/src/data/lessons/six-languages.json).
Sources: oba-original — Original lesson six-languages, section six-languages-evidence; canonical reference behavior.

## quality-precision · revision 1

In the synthetic exercise TP=4, FP=1, FN=2 and TN=3, what is precision?

A. 4/6 ≈ 66.7%.
B. 7/10 = 70%.
C. 4/5 = 80%.
D. 4/10 = 40%.

Key: C. Precision counts labeled positives among predicted findings: TP/(TP+FP)=4/5. These synthetic labels establish no field-accuracy claim.

Lesson: [tuning-quality / tuning-quality-counts](../web/src/data/lessons/tuning-quality.json).
Sources: oba-original — Original lesson tuning-quality, section tuning-quality-counts; canonical reference behavior.

## quality-recall · revision 1

For that same synthetic exercise, how should recall and unknown assessments be handled?

A. Recall is 80%, and unknown means true negative.
B. Recall is 70%, and unavailable intervals need no record.
C. Recall is 40%, and coverage is irrelevant.
D. Recall is 4/6 ≈ 66.7%; unknown assessments need a separate coverage record.

Key: D. Recall is TP/(TP+FN). Unknown is not silently a labeled negative; changing settings needs an independent evaluation set and explicit evidence scope.

Lesson: [tuning-quality / tuning-quality-counts](../web/src/data/lessons/tuning-quality.json).
Sources: oba-original — Original lesson tuning-quality, section tuning-quality-counts; canonical reference behavior.
