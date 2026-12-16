# Electrical unit term witnesses

The schedule runtime roles already declare SI ampere and watt. The maintained
role validator found that their QUDT identifiers were absent from the local term
extract. This addition retains every byte of the existing extract and appends
only the two subjects’ type and label assertions from the pinned
[QUDT 3.4.0 source](https://qudt.org/3.4.0/shacl/qudt-all).

The downloaded full source SHA256 exactly matches the existing ontology lock.
The lock changes only its local extract hash and adds the two selected URIs.
The independent agent review checks all 51 added triples against that source
and confirms that every original triple remains. QUDT attribution and CC BY 4.0
terms remain documented in the ontology witnesses and third party notices.

This establishes term existence. It adds no point mapping, conversion, rule
equation, commissioned control behavior or new conformance credit. The isolated
candidate validator passes all 94 roles. Reports captured before this specification
change are retained as an earlier source snapshot; final reports require fresh
execution against the updated specification.
