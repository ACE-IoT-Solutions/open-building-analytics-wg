# Frozen prepared native streaming contract

Basec1909d619f7ad9dc7e26429a1cb0638450202a81, SAME retained checkout/new feature branch.
Prior performance/source/proof branches stay immutable. No new worktree or Root writes.
This contract/control ledger precedes implementation and all new native execution.

Add PreparedRuleState::new(id,&Params,max_observations)->Result<Self,String>,
try_step_ref(&Sample)->Result<SampleOutput,PreparedStepError>, finish()->RuleOutput.
Constructor uses existing canonical RuleState availability/parameter validation first. It
provisions N physical output slots and N*(MAX_CONTROL_EVENTS+1) timeline/history/window slots,
checked for usize overflow and fallible allocation. Both existing control-event schedulers will
use ONE shared MAX_CONTROL_EVENTS=3 derived from the actual two test boundaries plus one mode
expiry. No sample-density/poll assumption. Existing owning State/RuleState/batch/finish semantics,
row normalization, predicates, summation order, unknowns and error messages stay unchanged.

Only built-in16canonical native rules qualify; retrospective policies and external generic
Kernel callbacks do not inherit this interface. Budget is explicit, not an unbounded edge
history promise. Borrowed input retains the caller's initialized map; caller updates existing
values in place. finish creates an owned allocating snapshot OUTSIDE the hotpath. No series,
diagnostics or window anchors are truncated. Infinite no-retained-series mode is deferred.

After initialization, borrowed successful steps and declared finite/order/capacity refusals
must perform zero allocations AND deallocations. Validate finite time, strict increase from
last accepted time, then remaining N BEFORE any fold/scratch/cut/summary mutation. Decrement
budget/update accepted timestamp only after success. Public typed variants are
NonFiniteTimestamp, NonIncreasingTimestamp, CapacityExceeded, InvariantViolation; they own no
String. Private typed fold errors preserve all exact existing String adapter messages.
Unexpected internal invariant failure is a bug, not a fabricated scientific/source refusal.

Frozen controls in controls.json declare refusal priority and arithmetic before execution.
Original canonical vector/input/expected bytes are pinned in _generated/inputs.json; they are
not newly generated expectations. New allocation measurements are mechanical/regression
proof; existing independent vectors establish science. No upstream oracle or performance retry.

The dev-only profiler candidate allocation-counter=0.8.1 is source-audited before compilation.
Its registry checksumbeb9e990c0a33699f1984d85a6abead615ccc72dd8130bf3e15dcabe2ca149c9
matches downloaded crate. No dependencies/build script; edition2021; dualMIT/Apache2.0. No
rust-version declared, so Rust1.85 compile must be observed rather than assumed. Its safe
measure API uses a fixed64-entry thread-local counter stack and System allocator wrapper.
Only dependency code implements unsafe GlobalAlloc; no authored unsafe allocator/hooks.
count_total=0 plus count_current=0 establishes no allocations/deallocations (negative current
captures freeing preexisting objects); bytes_total/current also checked. Positive allocation
and deallocation sentinels are frozen. Counters/fixtures/assertions/snapshots initialize outside
measured closures; no opt_out of the steps. Profiler is never a production/WASM dependency.

Sources: [pinned API](https://docs.rs/allocation-counter/0.8.1/allocation_counter/),
[versioned crate](https://crates.io/crates/allocation-counter/0.8.1). Exact archive/source/license
pins and external original download are retained in _generated/profiler-audit.json. This is not
a successful MSRV/count claim until actual first compilation/control results are saved.

Pre-execution closure correction: original inputs.json assumed id→folder for flatline and
recorded0cases there (source-only preparation defect, before any implementation/native run).
The active frozen index is inputs-v2.json, using the exact existing CLI mapping
oba.sensor.flatline→rules/oba/sensor-flatline and requiring >=7cases for EACH16rules. Original
first index remains unchanged; only exact missing existing card/vector bytes were added.
