# Parent-process obligations before hot-water contracts

The five extracted leaf predicates are not complete diagnostic contracts.
PNNL-27338 Figure 4.2 (printed4.4) collects time-step averages of differential
pressure, its target, pump commands and outdoor temperature before calling the
high-pressure diagnostic. When target data is available, it evaluates the mean
absolute tracking error divided by the mean target against the configured
percentage allowance. That control-quality branch can prevent the leaf call.
The main-process default allowance is ten percent. Figure 4.3 similarly governs
the temperature diagnostics; its exact collection, tracking and call branches
must be reviewed before any native predicate is admitted.

Time-step aggregation also matters: the report averages the available pump
command array at each observation. A single-pump command, an average restricted
to running pumps and an average of all configured pumps are different bindings.
The source contract must identify the actual cohort and empty/missing-array
behavior. Boiler-operation proof is an independent prerequisite.

Resolve the120-minute main collection and60-minute leaf defaults at their actual
call boundary. A standalone leaf interpretation needs a named scope and cannot
be described as complete parent-process parity. Counts and elapsed spans use
the collected eligible observations; source omissions, failed prerequisites and
dataset reinitialization need explicit histories, not an assumed G36 gap policy.

Daily reset diagnostics also need their actual trigger and collection semantics:
an observation crossing a configured calendar boundary, a scheduler event and
end-of-file completion are different events. A UTC observation does not itself
choose a building's reporting day. No previous-window fault-duration projection
or synthetic completion is authorized by this intake.

These are additional source-review obligations. They add no resolved timing
policy, expected arrays, schemas, cards or kernels; the earlier reviewed leaf
extraction remains unchanged.
