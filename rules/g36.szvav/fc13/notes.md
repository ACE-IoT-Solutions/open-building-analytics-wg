# Supply air too warm at full cooling command

This is an original teaching page for a draft metadata card, not a commissioned control.
Its source equation and applicable states are independently read; native execution
is absent. Use this metadata only with the named C7 operational policy.

## Physical question

Bind the own-AHU cooling setpoint, not the heating/economizer setpoint even if both happen to match in one trend.

The cooling target is a separate current role. A valid cooling command below 99% makes the conjunction false; an out-of-domain command makes context unknown.

## Inputs and interpretation

Omit associated cooling tests when the cooling path is structurally absent. Structurally unavailable equipment is different from a missing
current cell. Absolute temperatures are °C and allowances/differences K. Current
commands, targets and mode evidence must not be replaced by averaged values.
Default means are 300 s over supplied 60 s observations with independent banks. The
small arithmetic vectors explicitly set windows/delays to 0 to isolate comparisons;
they do not prove the default warmup/timing behavior. Frozen operational controls
separately discriminate banks, delays, proof, suppression and moving-hour history.

## Reading the examples

The normal/fault/threshold records are literal hand choices, not outputs from a
fault engine. The threshold record preserves the equation's strict or inclusive
relation. Off proof stops assessment without proving the physical equation false.
A missing required current input is unknown, never healthy. The irregular record
contains a missing 60 s step: no interpolation or evidence is created across that gap.

## Reporting and limits

Operator suppression keeps eligible running time active and preserves actual raw
and unsuppressed-confirmed diagnostics, while public alarm coverage/fault is gated.
Unknown context and unknown reportability cannot become known-other or suppressed.
A screening alarm points to investigation, not a guaranteed root cause. No complete
licensed-guideline compliance or ASHRAE endorsement is asserted. The three authored
figures show only data roles, processing and applicability; they reproduce no source
artwork. Metadata is readable; native admission remains pending.


## Available implementations

All six runtime capabilities are unavailable. These literal hand examples are review evidence, not live demonstrations or native execution results.
