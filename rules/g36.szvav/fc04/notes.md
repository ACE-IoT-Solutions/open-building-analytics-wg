# Excessive diagnostic-state changes

This is an original teaching page for a draft metadata card, not a commissioned control.
Its source equation and applicable states are independently read; native execution
is absent. Use this metadata only with the named C7 operational policy.

## Physical question

Current heating, cooling and common outdoor-damper commands define diagnostic context. Served-zone-group mode changes drive a separate suppression timer.

Count valid transitions in a moving left-open hour, not a wall-clock bucket. Known-other 5 is real context and is countable; unknown input is a break, not a state 5 sample.

## Inputs and interpretation

No temperature sensor is required by the transition condition. Structurally unavailable equipment is different from a missing
current cell. Absolute temperatures are °C and allowances/differences K. Current
commands, targets and mode evidence must not be replaced by averaged values.
The state counter needs 3600 s of continuous known-running history over supplied 60 s
observations; it introduces no temperature bank. Count-boundary vectors explicitly
set mode/alarm delays to 0. The separate timing-default record keeps both 1800 s
delays and demonstrates their interaction with the history requirement.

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
