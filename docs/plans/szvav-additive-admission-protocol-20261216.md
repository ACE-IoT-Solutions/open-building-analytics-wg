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
The proposed key is oba-unitary-szvav-json-v1; its record contains:

- status: not_implemented, implemented or verified, scoped only to this profile;
- path: exact language public wrapper path;
- policyId: oba-g36-fcu-sz-60s-v1;
- classifierId: oba-g36-sz-common-oa-state-v1;
- stateScope: derived-only-v1;
- authorityId: oba-szvav-native-hand-20261216-v2;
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
status. A family-level explicit profile selector may show "Derived raw v2: 253/253" with its
bounded state scope, independent authority and report links. Show alongside it
"Legacy condition: open (363)" and "Shared operational policy: open (155)".
Single-card views must instead show that card's own manifest subset count.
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

## Root review and concrete backend contract (2026-12-16)

Root approved separate additive profile infrastructure and required exact transport /
CURRENT authority IDs, disjoint global/profile provenance and evidence namespaces,
validated preservation inventories, and per-card subset counts. No global capability,
public availability gate or UI promotion was approved. This batch implements backend
schemas, runner dispatch and independently addressed profile matrix cells only.

The profile key is the actual transport ID `oba-unitary-szvav-json-v1`. The immutable
CURRENT authority is `oba-szvav-native-hand-20261216-v2`. Family totals are 253 native
and 363 legacy; each card's cells count only its own manifest subset. The 155 shared
controls occur once under matrix.policyObligations, never as a per-card denominator.

Schema versions and paths:

- `spec/profile-capability.schema.json`: `oba-profile-capability-v1` records, optional
  `implementations.<language>.profiles` map in existing rule-card schema.
- `conformance/profile-results.schema.json`: `oba-profile-report-v1`, separate from
  unchanged global `conformance/results.schema.json`.
- `spec/profile-membership.schema.json`: `oba-profile-membership-v1`.
- `spec/evaluation-profiles/registry.json`: `oba-profile-registry-v1`, exact profile key
  mapped to manifest path/SHA-256.
- `spec/evaluation-profiles/szvav-derived-v1.json`: exact 253 `(ruleId,caseId)` pairs,
  authority/transport/state scope, and old preservation inventory path/SHA-256.

Concrete proposed Python card excerpt (not applied to actual cards):

```json
{
  "implementations": {
    "python": {
      "status": "not_implemented",
      "path": null,
      "profiles": {
        "oba-unitary-szvav-json-v1": {
          "schemaVersion": "oba-profile-capability-v1",
          "status": "implemented",
          "path": "packages/python/src/open_building_analytics/unitary_szvav/public.py",
          "policyId": "oba-g36-fcu-sz-60s-v1",
          "classifierId": "oba-g36-sz-common-oa-state-v1",
          "stateScope": "derived-only-v1",
          "authorityId": "oba-szvav-native-hand-20261216-v2",
          "membershipManifest": {
            "path": "spec/evaluation-profiles/szvav-derived-v1.json",
            "sha256": "0324b0ee5ed0e727e6a7ce7113796bb7adcf18c6aebde3f5a05a6a4886ebf8a5"
          }
        }
      }
    }
  }
}
```

Concrete profile report shape (results array shows one row for shape only; a valid
family report requires all 253 exact manifest pairs, no omission or duplicates):

```json
{
  "schemaVersion": "oba-profile-report-v1",
  "evaluationProfile": "oba-unitary-szvav-json-v1",
  "membershipManifest": {
    "path": "spec/evaluation-profiles/szvav-derived-v1.json",
    "sha256": "0324b0ee5ed0e727e6a7ce7113796bb7adcf18c6aebde3f5a05a6a4886ebf8a5"
  },
  "language": "python",
  "corpusDigest": "computed from actual final sources; 64 lowercase hex characters",
  "results": [
    {
      "ruleId": "g36.szvav.fc02",
      "caseId": "native:fc02-healthy",
      "level": 2,
      "pass": true,
      "differences": [],
      "implementationVersion": "0.1.0",
      "runtimeVersion": "3.13"
    }
  ]
}
```

The implementation validates old file hashes and condition identities whenever profile
membership is loaded. Source drift rejects admission. Profile digest hashing starts
with `oba-profile-corpus-v1` plus profile/language and includes global corpus inputs,
profile schemas/loader/manifest, freeze closure and native JSON runtime resources.
It cannot equal or substitute a global corpus digest. Both report loaders reject the
other namespace; direct matrix calls also exclude profile reports from global evidence.
A profile-only report cannot make a global cell verified. Missing/stale profile records
cannot establish profile verification; these schemas do not activate the public gate.

Python runner: `python -m conformance.profile_runner --profile
oba-unitary-szvav-json-v1 --language python --out PROFILE_REPORT.json`. Native Python
conformance CLI also accepts explicit `--profile`. Rust CLI `profile-conformance
--profile ... --out ...` delegates authority/report orchestration to the same loader
and executes its built public raw CLI, never a private evaluator. Actual cards have no
profile capability records and remain globally NIM, so production invocation refuses
until independent schema/gate admission. Physical overlays remain separate evidence.

Matrix CLI accepts `--profile-reports FILE...`; normal report arguments remain global.
Outputs add `rules[].profiles[transport].languages` with per-card counts and a single
`policyObligations` entry. Existing `rules[].languages` retains global semantics.
Profile schemas permit future named families/adapters, but this batch registers only
SZVAV. FCU capability, required-case handling and its 13 legacy full-response conflicts
are unchanged and remain subject to separate Root review.


Backward compatibility is a publication constraint as well as an optional field:
actual card bytes are unchanged in this batch. An old strict reader may reject a
future card containing profiles. Therefore future publication must retain the old
card representation for existing clients and expose new profile declarations only
through a separately negotiated/versioned catalog representation. Do not silently
insert these proposed fields into an old-client feed. The current generated reader
accepts both old cards and the proposed optional profile shape; schema tests cover both.


Implementation version comes from Python package `__version__` or compiled Rust CLI
`profile-metadata` (Cargo package version and build Rust version), not a hardcoded
report value. Rust public JSON responses use strict duplicate/non-JSON admission,
then binary64 decoding of both integer and float tokens with finite-value validation.
Thus JSON numeric kind is distinct from Boolean, and `-0`/`-0.0` retain their sign.
The exact comparator checks binary64 bits and full object/list structure. Its source
`conformance/unitary_fcu.py` is explicitly part of profile provenance, alongside runner,
CLI dispatch, matrix and resource inputs. A declared available profile with missing,
stale, failing or insufficient-Level-2 evidence is failing; absent/unavailable
capability stays not implemented. No persistent validation cache is introduced.
