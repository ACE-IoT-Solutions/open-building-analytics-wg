# Additive source identity erratum

The frozen source packet's source-pins.json explicitly calls e75c9d7 an
**intakeCommit**. The proposal at fd787161 incorrectly called it an OpenFDD
upstream commit. The original proposal and every packet byte remain unchanged.

Verified against the original intake source-pins.json and README retained in
`_generated/source-identity-erratum`, the actual upstream repository is
https://github.com/bbartling/open-fdd and its source commit is
`16b34032255f76fc4ff527c094c1b63f6f7085bd`.
`e75c9d7be19bb030a7c84059e1121e35b52fe198` is the reviewed OBA source-intake
commit. Every overlapping source member matches the intake's upstream SHA256.
PostgreSQL source identity and all mathematical/ABI requirements are unchanged.

Root reviewed the cards against primary SQL. Derived card source locators,
derivedFrom, source registry URL/citation and qualified-role sourceQualification
now distinguish upstream and OBA intake identity. The source-record identifier
openfdd-reset-trim-e75c9d7 identifies this reviewed intake, not upstream identity.
`source-identity-erratum-pins.json` preserves original draft card preimages and
pins corrected cards and additional source provenance. These are controlled
editorial corrections before canonical admission, with no expected-value changes.
The per-equipment SQL rp GROUP BY scope is explicit in both derived procedures;
no cross-equipment global fan/proof count is inferred.

The intake README is preserved as `intake-README.md.raw` because its original
relative links refer to the external intake tree. Its exact original bytes and
Git object path remain pinned; it is a source witness, not local documentation.
