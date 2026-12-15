# Supply air too cold at full heating command

This is an original teaching candidate, not an admitted rule or commissioned control.
Its source equation and applicable states are independently read; native execution
is absent. Use the candidate only with the named C7 operational policy.

## Physical question

Use the own-FCU supply sensor and current supply target, with current heating command. Feedback position and terminal reheat are different signals.

Separate a temperature deficit from a full-command condition. A valid heating command below99% makes the conjunction false; an invalid command is unknown rather than healthy.

## Inputs and interpretation

Omit when the heating coil is structurally absent. A missing installed command is not absence. Structurally unavailable equipment is different from a missing
current cell. Absolute temperatures are °C and allowances/differences K. Current
commands, targets and mode evidence must not be replaced by averaged values.
Default means are300s over supplied60s observations with independent banks. The
small arithmetic vectors explicitly set windows/delays to0 to isolate comparisons;
they do not prove the default warmup/timing behavior. Frozen operational controls
separately discriminate banks, delays, proof, suppression and moving-hour history.

## Reading the examples

The normal/fault/threshold records are literal hand choices, not outputs from a
fault engine. The threshold record preserves the equation's strict or inclusive
relation. Off proof stops assessment without proving the physical equation false.
A missing required current input is unknown, never healthy. The irregular record
contains a missing60s step: no interpolation or evidence is created across that gap.

## Reporting and limits

Operator suppression keeps eligible running time active and preserves actual raw
and unsuppressed-confirmed diagnostics, while public alarm coverage/fault is gated.
Unknown context and unknown reportability cannot become known-other or suppressed.
A screening alarm points to investigation, not a guaranteed root cause. No complete
licensed-guideline compliance or ASHRAE endorsement is asserted. The three authored
figures show only data roles, processing and applicability; they reproduce no source
artwork. Exact future schema shape and full native admission remain pending.
