# Native canonical streaming on an edge process

The 16 canonical native rules (G36 MZVAV FC01–15 and sensor flatline) share the same
normalized fold in batch and streaming. Dedicated retrospective Source, APAR, AIRCx,
VPACC, unitary, schedule/reset and aggregate profiles retain their own batch contracts.
Catalog availability alone does not make a rule streamable. These are educational
reference screening implementations, not commissioned controls.

`RuleState` is the existing growing archive API. Its owned `Sample` input transfers and
drops the caller's role map, histories/output arrays can grow, and `finish` returns an
owned snapshot. It has no allocation-free promise. Existing signatures/semantics stay intact.

`PreparedRuleState` provisions a finite physical-observation budget once. Its
`try_step_ref(&Sample)` borrows the caller map and performs no heap allocations or
deallocations for successful steps or declared timestamp/capacity refusals after initialization.
Construct the map/role keys once and update existing values in place. The measurement values,
proof/windows/confirmation/control cuts and output fields follow the same canonical semantics.
Timestamps remain the existing finite, strictly increasing binary64 UTC-second interface;
this API does not change any other profile's exact clock owner or input contract.

```rust
use oba_rules::{Params, PreparedRuleState, PreparedStepError, Sample};
use std::collections::BTreeMap;

let mut state = PreparedRuleState::new("oba.sensor.flatline", &Params::new(), 2).unwrap();
let mut row = Sample {
    timestamp: 0.0,
    values: BTreeMap::from([
        ("sensor_value".into(), Some(5.0)),
        ("supply_fan_operating_status".into(), Some(1.0)),
    ]),
};
state.try_step_ref(&row).unwrap();
row.timestamp = 60.0;
*row.values.get_mut("sensor_value").unwrap() = Some(5.0);
state.try_step_ref(&row).unwrap();
let snapshot = state.finish(); // Owned snapshot allocation is outside stepping.
assert_eq!(snapshot.raw.len(), 2);
row.timestamp = 120.0;
assert_eq!(state.try_step_ref(&row), Err(PreparedStepError::CapacityExceeded));
assert_eq!(state.accepted(), 2);
```

Capacity counts accepted physical rows across ALL chunks, including off/unknown rows;
synthetic control cuts do not consume that row budget. At initialization, N rows reserve
N original outputs/diagnostics and `(MAX_CONTROL_EVENTS+1)*N` timeline/history/window points.
The shared scheduler constant is 3: commissioning start/end and mode expiry. No sampling-density
or minimum poll assumption is made, and no window evidence/series is silently discarded.
Checked overflow or storage reservation failure is an initialization error.

Finite timestamp, strictly increasing timestamp and remaining row capacity are checked in
that order before changing scratch, windows, timers, cuts or summary accounting. Rejection
preserves the previous completed history; it does not give that final row a new held interval.
Errors are small typed values without owned strings. Existing owning/legacy string error
adapters keep their original messages. An internal invariant error indicates a bug, not a
scientific assessment or a new source refusal.

Provision the full horizon before stepping. This is not an infinite-history promise;
starting a new state resets history and is not a continuation workaround. The existing
allocating archive API remains available when unknown/unbounded storage growth is intended.
A future non-retained output sink requires a separate contract; it is not inferred here.

`finish`, initialization, caller-created input maps, serialization and caller formatting/logging
may allocate. Keep those outside the measured hotpath. Repeatable snapshots remain independent,
and stepping can continue after `finish` while capacity remains. Allocation-counter tests use
only a safe dev-only profiler and explicit positive allocation/deallocation controls; that
profiler is not a production/WASM dependency. Existing independent conformance vectors and
batch/stream comparisons remain scientific acceptance evidence.
