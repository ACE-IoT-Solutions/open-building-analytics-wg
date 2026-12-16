# Proposed additive SZVAV admission protocol

Status: design for Root review. No schema, public gate, capability or matrix change
is authorized by this document. Rules are educational reference screening logic,
not commissioned controls.

## Existing evidence and contract

The audit pins 363 condition cases across fourteen SZ cards and 155 shared FCU/SZ
operational controls: 131 original plus 24 additive controls. Original IDs, bytes,
expected values and scope remain authoritative. These shared component/policy
controls are not 155 additional condition cases for each SZ card.

Legacy condition metadata uses its own binding/parameter vocabulary. For example
fc02/fault uses H=100, modeChangedAt, allMeasurementWindowSeconds and
 testModeStartedAt=-1. Native raw admission requires its explicit strict contract.
Abstract operational controls can supply branch truth values, a single channel/window,
or summary intervals. They are incomplete raw requests. The legacy contract also
permits qualified supplied states; native derived-only v1 does not.

The matrix currently requires non-regression vectors/*/case.json IDs. Simply enabling
SZ globally sends both runners into generic CSV/canonical evaluation, which the native
API correctly rejects. Adding native: result IDs also fails ordinary known-ID checks,
which recognize legacy directory names. Do not copy the FCU special branch that
replaces required cases: the SZ legacy 363 remain required in their original scope.

The results schema has no profile or out-of-scope field and requires Boolean pass.
An unexecuted obligation cannot be represented as a passing row. Provenance currently
includes native vector bytes but needs explicit SZ loader/freeze/source closure and
Python/Rust JSON resource inputs before profile reports become fresh evidence.

## Proposed schema and backward compatibility

Keep implementations.<language>.status/path with their present global meaning and
values. Existing clients continue to see not_implemented for global SZ capability.
Add an optional implementations.<language>.profiles map only after schema review.
The proposed key is oba-unitary-szvav-json-diagnostics-v1; its record contains:

- status: not_implemented, implemented or verified, scoped only to this profile;
- path: exact language public wrapper path;
- policyId: oba-g36-fcu-sz-60s-v1;
- classifierId: oba-g36-sz-common-oa-state-v1;
- stateScope: derived-only-v1;
- authorityId: oba-szvav-independent-hand-v2;
- membershipManifest: immutable native253 inventory path and SHA-256.

An absent profiles map means no profile capability. An unknown profile fails closed.
A profile status cannot change the global status or satisfy a legacy/global query.
Do not overload global path with a profile implementation declaration. Existing card
schemas with additionalProperties=false require coordinated schema/type generation;
version and migration rules must be approved before writing new fields.

The native public API would explicitly select this exact profile (a named API default
may retain today's derived-only call signature, but must resolve the exact record).
Its availability gate must validate the profile status, exact path/policy/classifier,
rule ID/family/condition and exact JSON types before payload decode, resources or file
access. Generic APIs keep their truthful global refusal. This changes today's global
status gate and therefore requires Root review and a separate implementation change.
No caller-provided state profile is inferred or admitted.

Add an evaluationProfile field to a new versioned profile-report schema. Keep the
current global results schema and report meaning unchanged. Profile reports carry
ruleId/caseId, Level 2, pass/differences, implementation/runtime versions and actual
profile corpusDigest. A profile-membership manifest defines exactly allowed/required
IDs and comparators. Store pending profile reports outside conformance/results until
the matrix dispatcher understands this contract. Never fabricate successful old rows.

## Runner and matrix protocol

1. Preserve all 363 legacy IDs and 155 operational IDs with their hashes in independent
   inventories. Add exactly 253 native: IDs from conformance.unitary_szvav.native_cases.
   Verify CURRENT v2, every source pin and all 759 assets before executing requests.
   Preserve superseded v1 evidence without using it as the current expected oracle.
2. Add explicit profile dispatch in both runners before generic CSV dispatch. Execute
   original raw literals through production public APIs and compare full envelopes,
   exact JSON kinds and binary64 values. Keep full public responses in diagnostics.
   Missing, duplicate, unknown and cross-profile IDs fail closed.
3. Add distinct matrix scopes: legacy condition (363), derived raw v2 (253), and shared
   operational policy (155). Count policy controls once at policy scope, with explicit
   applicability links rather than duplicated per-card success claims. Each scope has
   its own required=known manifest IDs and compatible report schema. A native profile
   report cannot satisfy another cell. No single 616-case aggregate replaces these.
4. Unexecuted old scopes show open/unexecuted with zero executable coverage, retaining
   their full required counts and authority links. The derived profile may show its
   independently established 253/253 without implying legacy or operational closure.
   No global implemented/verified inference follows from a passing profile cell.
5. Hash the profile manifest, loader, immutable freeze/source closure, runtime resources,
   implementation/CLI sources and all preserved legacy authority into actual profile
   provenance. Generate reports after final merged source exists; never patch digests.

## Explicit profile UI and existing clients

The default catalog and existing clients retain the truthful global not_implemented
status. A new explicit profile selector may show "Derived raw v2: 253/253" with its
bounded state scope, independent authority and report links. Show alongside it
"Legacy condition: open (363)" and "Shared operational policy: open (155)".
Do not display the profile success as a generic rule verification badge. Examples and
run controls must require selecting the admitted derived profile and its raw contract.
The profile UI must state that supplied states are unsupported and use only the
approved profile's WASM/worker path once that separate frontend integration is admitted.
This document proposes behavior; no UI changes are part of this audit.

## Closing old obligations without manufacturing context

A later additive qualification ledger must reference each original ID and file hashes.
Independent review must establish complete raw hardware, roles, commands, clocks,
allowances and windows from explicit evidence. Do not reconstruct missing histories
from provided means, abstract OR truth values, summary intervals or state numbers.
Missing evidence leaves the original obligation unresolved. Any independently authored
qualified fixture receives a new ID and cannot replace or rename the old obligation.
Compare separately approved common scientific fields only, label that limited scope,
and retain original full expected bytes and diagnostic differences.

Supplied-state execution remains a future interface/policy admission with qualified
classifier/source identity. Component witnesses may later use separately declared
public component contracts or complete trace assertions; they are not raw-profile
passes today. Global promotion needs a separate Root decision on these open scopes.

## Gates before implementation

Root approves the card/profile/report schemas, capability gate semantics, separate
matrix scopes and backwards compatibility. Independent review confirms inventories.
Both languages pass 253 exact public requests, all physical package/control variants,
and membership rejection checks. Final-source provenance is generated and validated.
Only then may the bounded profile be exposed; globals stay unchanged unless separately
reviewed against all their obligations.
