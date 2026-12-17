# Open Building Analytics specification

Version: see `VERSION`. Workstream S owns this specification.

This specification describes rule identity, provenance, role-based inputs, SI parameters,
evaluation, outputs and independent conformance vectors. Data transport, storage, scheduling,
alarm routing and root-cause ranking are outside its scope. Reference implementations are
educational screening tools; they are not commissioned controls or compliance determinations.

## Vocabulary

| Term | Meaning |
|---|---|
| rule | One precisely defined diagnostic algorithm, with one stable id. |
| family | A set of rules sharing an authoritative origin. |
| variant | A different rule addressing a related physical condition. |
| role | The physical meaning of an input, independent of its database name. |
| binding | A mapping from a role to an ontology term or site point. |
| parameter | A configurable constant with a unit and declared bounds. |
| gate | Evidence that evaluation applies at a sample. |
| holdoff | An elapsed period during which evaluation is suppressed after activation. |
| confirmation | An elapsed uninterrupted raw-fault duration required before reporting. |
| raw fault | A three-valued predicate result after applicability and preprocessing. |
| confirmed fault | A raw fault that has satisfied confirmation. |
| coverage | The elapsed active interval with an assessable raw result. |
| status | Summary classification: fault, pass, not_assessed or not_applicable. |
| vector | Input and independently justified expected output for one case. |
| conformance level | Level 1 compares summaries; Level 2 additionally compares series. |

## Identity and families

Ids are stable, lowercase, dot separated, and never reused. A family has one provenance and one
set of semantics; differences are linked variants rather than hidden modes. Families are
`g36.mzvav` (15), `g36.szvav` (count pending public-source audit), `g36.fcu` (5), `openfdd`
(89 at the roadmap pin), `apar` (28), `vpacc` (3), `aircx` (17) and `oba` (original rules).
Directories are `rules/<family>/<local-name>/card.yaml`. The authoritative id is inside the card.
The slice is `g36.mzvav.fc01`, `g36.mzvav.fc04`, `oba.sensor.flatline`.

## Review and versions

`draft` means first authored or generated. `reviewed` requires a second named reviewer to check
provenance, equations, defaults and independently recompute the example. `verified` additionally
requires at least two native language implementations to pass all conformance cases. Passing
vectors alone does not establish source review. Cards record reviewer names and dates when known;
no reviewer may be invented. Review state is distinct from a matrix language cell.

Increment `revision` whenever logic, defaults, parameters or vectors change. Retain ids through
revisions. Spec semantic versions are independent of package versions. Record spec changes in
`CHANGELOG.md`; a breaking spec change requires every result file and the matrix to be rebuilt.
Spec 1.0 remains unfrozen until the M6 gate proves the G36 set in all six languages.

The [G36 operating-state contract](operating-state.md) defines explicit input binding and the
opt-in state applicability stage introduced in0.2.0. Its independent examples live under
[classifiers/g36-mzvav](../classifiers/g36-mzvav/README.md), outside catalog cards.

## Additive source-profile card compatibility

Schema 0.3 introduced reading the original canonical 0.2 cards without editing their bytes.
[compatibility.json](compatibility.json) records the readable versions. The new
[Open-FDD PostgreSQL source profile](profiles/openfdd-postgres-16b34032-v1/README.md) is an explicit
separate pipeline and family, with qualified source operands and an SI adapter. Its row/time,
numeric and source-summary contracts do not replace the canonical stages above. Read the
profile's limits and pinned SQL witnesses before comparing variants.

Catalog/list/describe support does not establish a numeric kernel. Definitions without native
capabilities remain inspectable; evaluation refuses them explicitly. The source cards remain
draft until their own source review and native acceptance steps are admitted. Package metadata
separates current readable card schemas from the unchanged native canonical 0.2 behavior.


## Additive aggregate metadata 0.5

Spec0.5 reads original0.2/0.3/0.4cards unchanged. A separate OA-1 aggregate-only
profile uses explicitly versioned capability/membership-v2 without invented
classifier/state fields; v1 branches retain their exact contracts. All OA global
and profile capabilities remain unavailable. A registry/card is inspectable
metadata, not an executable kernel. See minimum-oa/v1/README.md and the0.5changelog.
A future production/SDK admission requires separate review; canonical native0.2,
fixed-six and SZ profile/policy scopes do not change.

## CHW-1 metadata 0.6

The separate [CHW-1 exact aggregate profile](chw-low-delta/v1/README.md) introduces
Level 1 source aggregates and nine explicit numeric SI roles. Existing Boolean
roles, Celsius source roles and every older card/schema branch remain readable.
The initial CHW card is metadata-only, with all global/profile language records
unavailable. Schema alternatives for later qualified Python/Rust profile paths
do not themselves grant availability or sample-level conformance.
