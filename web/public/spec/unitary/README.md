# Fan-coil and single-zone unitary metadata

The `oba-g36-fcu-sz-60s-v1` policy has 19 draft metadata cards: five fan-coil
conditions and single-zone conditions 2–15. Single-zone condition 1 is not used.
The governing public sources are Addendum e to Guideline 36-2024 and Addendum p
to Guideline 36-2021. The original source intake, operational decisions and
independent hand reviews are retained under
[unitary metadata evidence](../../docs/evidence/unitary-metadata/README.md).
No licensed guideline text, table or source artwork is reproduced.

Metadata version 0.4.0 is additive. The numerical Source contract remains 0.3.0;
the original 0.2 and 0.3 cards, expectations and native implementations are
unchanged. Every unitary language capability is `not_implemented`. Readable
metadata, expression diagrams and hand vectors are not execution support.
Future native packages must explicitly admit this policy before claiming it.

## Separate namespaces and bindings

`pipeline.unitary` binds the immutable policy, equipment family, condition and
family classifier. It does not use the Source-only `pipeline.profile` branch or
APAR/VPACC policy fields. `unitaryOperand` is valid only inside the dedicated
unitary expression and math presentation namespaces. The read-only registry
records operand units, current/mean/parameter stages, physical scope and
condition applicability. It is not an AST numerical evaluator.

The fan-coil classifier has heating, neutral and cooling states 1–3, with known
other state 4. The single-zone classifier uses the qualified common outdoor-air
controller: heating at minimum OA, free cooling, mechanical cooling at full OA,
mechanical cooling at minimum OA, and known other states 1–5. Unknown inputs do
not become known other. Actual installed/absent coils, own operating status,
command percentages, active damper endpoint and served-group mode history are
explicit bindings. Feedback position, command, status and structural absence
are different evidence. Heating/cooling command roles are conditional: the
installed-coil binding makes its command column mandatory; structural absence
forbids a command binding and never demands a fabricated column or measured zero.
Their card-level optional listing is not a nullable command fallback. Measurement
roles are required only when the condition itself is structurally available.
A diagnostic-state change is not a served-group mode
change.

The two single-zone supply targets are distinct roles: the current
heating/economizer target and the current cooling target. Dedicated coil
reference stations retain their qualified upstream/downstream scope; no exact
ontology port or automatic MAT/SAT alias is asserted. Dedicated-station sensor
allowances have `default: null` and require commissioning. Published SAT/RAT
allowances are 1 K; MAT is 3 K; the OAT allowance depends on local/shared binding.
The positive 0.5 K fan rise is included only for a qualified sensor pair spanning
the fan, and otherwise is zero. Source signs differ by condition; no absolute
value or zero floor may replace the published signed relations.

## Operational policy

The supplied grid is 60 s, anchored to its first observation. Missing grid steps
are excluded gaps; duplicate, reversed, null or off-grid timestamps refuse
admission. There are no interpolated samples or synthetic CUSUM-style updates.
The final observation contributes no held duration. The independent measurement
banks require a complete 300 s held window and a known current measurement.
Proof off/unknown and gaps reset banks; unknown/unsupported state and mode or
alarm suppression preserve valid measurement history. Unknown/unsupported state
clears confirmation; continuously true supported-state transitions preserve it.

The initial startup delay is 0 s by OBA policy. The published default mode and
alarm delays are 1800 s, with a maximum commissioning test duration of 7200 s.
A future mode claim is normalized missing at the original observation. Operator
suppression gates the public alarm only: raw and unsuppressed confirmation remain
available and continue to mature. Unknown reportability is not suppression.
Counters require a continuous known hour and count changes in `(t-3600,t]`,
excluding the initial baseline. The adjustable strict threshold is
`count > maxTransitions`, whose published default is 7. The hour itself remains
fixed at 3600 s, and full command is the fixed 99% source operand. Initial startup
is fixed at 0 s; the FC6 shared separation and fraction thresholds retain 6 K and
30 percentage points. Metadata does not invent tuning ranges for those literals.

For single-zone condition 6, the shared mean temperature-separation guard is
three valued and requires current R/O evidence. Its false or unknown value gives
unknown assessment. The isolated `assessWhen` presentation operator makes this
explicit; ordinary Boolean AND must not turn a failed eligibility guard into a
healthy fault result. The distance branch uses independent R/M/O means plus their
required current measurements. The selected fraction method uses current
thermal temperatures or a qualified outdoor flow station, with a separately
qualified measured or derived total-flow binding. The full operation order and
parentheses are recorded in the registry. Fractions remain unclamped, exact zero
is distinct from a small denominator, and unrepresentable arithmetic is unknown.
A structurally absent MAT in station mode leaves a partial true/unknown OR; it
does not silently remove the distance branch or create healthy evidence.

Known running applicable or unknown-state time remains active, including warmup
and suppression. Known unsupported-state time is excluded. Public coverage
requires known reportability and known raw assessment. Fault duration uses public
confirmed truth. Positive fault time wins summary precedence. With all active
context and reportability known suppressed, `operator_suppressed` takes priority
over hidden predicate missingness/arithmetic/warmup; unknown proof, context or
reportability still takes priority. The complete approved reason precedence is
retained in the immutable operational witnesses.

## Conformance projection

The 470 condition controls are projections of independently reviewed literal
columnar or declarative RLE facts, not outputs from a new evaluator. Each has an
actual `case.json`, `input.csv` and `expected.json`. RLE expansion copies named
piecewise hand facts and command dictionaries; it does not classify, smooth,
evaluate equations, run timers or calculate summaries. The synthetic timestamp
origin is Unix epoch zero, preserving all original seconds and mode/test values.

Configuration refusals contain only a policy/error expectation; they do not
fabricate Boolean or duration results. The isolated missing-design control keeps
its full positive input rows and single-field deletion. The two older binding-only
controls have no invented input rows. The shared null-clock control
is separate from the 470 condition count. A missing-current-input kind is
`missing`, matching the existing S5 schema. Historical `normal`, `threshold`,
`off` and extra `edge` labels map respectively to `healthy`, `boundary`,
`gate_off` and `boundary`; their original labels and hashes remain in the
projection index. The 155 operational controls remain separate evidence.
