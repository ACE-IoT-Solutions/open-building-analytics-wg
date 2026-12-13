# Package identity and version policy

Owner choices confirmed in the active implementation session on 2026-12-13, relayed by the primary
agent. These are approved target names; approval does not reserve registry namespaces.

| Target | Approved name | Reservation state |
|---|---|---|
| Repository | open-building-analytics-wg | Existing repository name retained |
| Python distribution / import | open-building-analytics / open_building_analytics | Public lookup recorded; no registry reservation established |
| Rust library | oba-rules | Public lookup recorded; no registry reservation established |
| WASM crate | oba-wasm | Public lookup recorded; no registry reservation established |
| Rust CLI | oba-cli | Public lookup recorded; no registry reservation established |
| R package | openbuildinganalytics | Public CRAN lookup recorded; r-universe organization not registered |
| Xeto library | aceiot.oba | Approved name; runtime/repository reservation not established |
| npm WASM scope | Not selected | Optional publication scope still undecided |

The approved future home of the reusable APAR/G36 kernels currently in the sibling S223 explorer
is `oba-rules`. This decision does not itself migrate all kernels or change that explorer's
production dependency; the reuse comparison and later family work must preserve conformance.

Registry observations and HTTP responses are preserved in
[evidence/package-name-lookups.json](evidence/package-name-lookups.json). A missing public record
means no record was observed at that endpoint; availability can change and some registries permit
unlisted or otherwise reserved names. Do not publish under an inferred available name without
checking the registry account permissions and actual reservation/publication outcome.

Spec version is independent in spec/VERSION. Each language package has its own semantic version
and declares the spec version it implements. Python declares tool.oba.spec-version; other language
metadata must be checked as their packages mature. A package release attaches the exact conformance
report for its version; a spec1.0 freeze requires the six-language G36 milestone.

F6 remains incomplete until approved namespaces are actually reserved or alternatives chosen,
including the r-universe organization and any published npm scope. No publishing credentials or
registry reservations were established by these read-only lookups.
