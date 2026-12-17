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
