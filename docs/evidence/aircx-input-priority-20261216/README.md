# AIRCx whole-table refusal priority

The existing error contract orders static refusals by escaped JSONPointer. These
five controls are frozen before probing or changing either native boundary.
They cover escaped missing-column order, a missing column competing with a malformed
rows container, both missing frame fields, and malformed rows alone. Expected
code/path pairs follow that contract and the existing closed columns/rows shape;
no scientific result or existing 454-vector expectation is changed.

The R design identified the first two static differences. Root additionally found
that Rust did not reject missing root fields at the same whole-frame boundary as
Python. This packet makes those edge priorities explicit for all native ports.
Controls are administrative regression evidence, not new scientific conformance.

First actual runs reproduced one Python and three Rust administrative disagreements.
Python now checks missing columns before the rows container; Rust chooses escaped
missing-column order and enforces both required frame fields at the whole-frame
boundary. No numerical collector, binding domain, clock or scientific expected
value changed. The five new controls, 66 Python boundary tests and 23 Rust AIRCx
tests pass. Both normal native runners pass all original 454 AIRCx vectors, with
exact original case membership and current per-language corpus digests checked.
Scoped Ruff/format/Pyrefly, strict Rust workspace/all-target clippy, source length
and package mirror checks pass. Reports and first failures remain in the
[verification archive](_generated/verification.tar.gz); global reports were not
replaced with partial family evidence.
