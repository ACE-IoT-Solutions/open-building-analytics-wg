Clock produced-index ownership: limited source architecture CLEAR

Reviewed 91fb533a clock_index_proposed.py and OWNERSHIP-INVENTORY.md against the 13 byte-authenticated Source/native witnesses and previously reviewed Source Localizer. The owner binds actual produced Series and actual derived Index, preserving output storage/unit/name/order/subsets/duplicates. It stores neither caller tick arrays nor pandas attrs/global UTC-owner caches. Per-request ownership and aware UTC/naive storage are explicit invariants.

The utc_wall checked-add route agrees with Source Localizer160–202: a wall tick equal to NaT sentinel is not automatically missing; only input UTC sentinel is missing. Documented boxed-year/Timestamp and dateutil offset/refusal paths remain distinct from conversion and ordinary scalar Timestamp parsing. History and weather must retain separate owners and actual resulting indices.

No new blocker in this limited architecture. Resolver/provider/renderer callbacks and complete package propagation are explicitly unfinished; their domain and exact Source refusal behavior require the declared frozen component packet before wiring. This review does not qualify constructor/provider arithmetic, aliases, extended years, full logical index propagation or detectors. No imports, constructors, probes, builds, evaluator or test calls.
