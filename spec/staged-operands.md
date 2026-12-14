# Staged operands and input eligibility (additive 0.2 contract)

This extension describes authored meaning and presentation. It generates no native
predicate, and does not assert that a native implementation already supports the
new eligibility stage. Existing cards without these fields retain their semantics.

## Operand binding

An expression role leaf may declare `stage: current` or `stage: processed`.
`current` is the finite normalized observation held at that original sample or
eligible control event. `processed` is that role's independent smoothing window,
including its declared zero-window behavior. A processed reference must name a
role in `pipeline.smoothing.windows`. It cannot silently select an unrelated mean,
legacy aggregate, or current-value fallback during warmup.

A role leaf without stage keeps the legacy card-defined binding. Once qualified
symbols exist for a role, references to that role must specify their stage, so a
current/processed choice cannot be inferred from expression position.

Each qualified leaf has exactly one corresponding math symbol whose `role` and
`stage` match. A qualified symbol cannot share its LaTeX text with another symbol,
and two symbols cannot bind the same qualified pair. A symbol's stage requires a
role, not a parameter. Processed symbols must also name a declared window. The
symbol's meaning identifies current versus independently averaged evidence; graph
labels include `[current]` or `[processed]`. A physical point hover still binds to
the same role: temporal processing does not create another installed sensor.

The authored main LaTeX remains independently reviewable. Logic presentation uses
qualified symbols verbatim and emits a distinct eligibility equation/graph. Equal
numeric dimensions divided by one another yield a dimensionless ratio; temperature
and flow ratios therefore type-check against a ratio allowance. No numeric AST
evaluation is introduced by this type/presentation rule.

## Input eligibility

`pipeline.inputEligibility` is an optional expression with a Boolean result. Its
operator/leaf syntax is the same as the expression inside `logic`, including role
stages and parameter references. It requires independent `smoothing.windows` (an
empty window list remains valid for current-only eligibility).

Only true eligibility permits fault assessment. False or unknown yields unknown
raw and confirmed output, clears the confirmation streak and preserves measurement
banks, fan activation and startup-holdoff origin. Eligibility does not exclude a
proven-running, supported-state interval from active time: it contributes active
but uncovered time, using the existing coverage-floor and summary precedence.
Fan-off, unknown-proof, excessive-gap and diagnostic-state policies remain as
specified elsewhere. Measurements continue accumulating even while eligibility is
false or unknown. Current required-input validity remains separate from a known
past average, and cannot be bypassed by an eligibility expression.

Commissioning test mode does not bypass eligibility. It continues to override only
mode-change suppression and confirmation duration. Eligible control-timer events
re-evaluate this condition against held current inputs and the corresponding
independent windows; no eligibility boundary or confirmation deadline is invented.

For FC06, the averaged RAT/OAT separation guard and numeric-domain prerequisites
belong here. Putting them in a Boolean AND with the fault predicate would report a
healthy result when insufficient thermal separation actually makes the assessment
unavailable. The portal consequently shows eligibility separately and explicitly
explains its unassessed outcome. Staged cards must include a logic presentation
figure matching the typed analysis (including eligibility), so a stale figure cannot
silently omit the guard. Regenerate it with `scripts/logic_tools.py`.
These missing-data/timer choices are OBA semantics,
not additional statements attributed to the public guideline.
