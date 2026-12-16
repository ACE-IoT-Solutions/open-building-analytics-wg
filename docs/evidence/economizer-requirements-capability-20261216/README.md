# C6 requirements mapping capability correction

Baseline: `45adc378` (main). The requirements page still said every native C6
implementation was unavailable although all17 current draft cards declare native Python
and Rust APIs and their current catalog/matrix evidence is verified. This patch removes
that stale static capability claim and displays each linked rule's current per-target
catalog evidence. Loading, failed loading and a missing catalog rule remain explicit.
No observation evaluation is added to the page; the Rust WASM worker boundary is unchanged.

Implementation availability, definition status and legal/source review are separate.
The definitions remain draft. CEC source review remains intake-only for JA6.3.1(f)
fault categories. The final2024 IECC clause remains unverified. No local adoption,
certification or compliance is inferred from implemented/tested screening logic.
The five existing category-to-rule link sets are unchanged. Damper response retains
only indirect evidence and an explicit missing measured actuator-response coverage gap.
No additional family mapping is invented; the wider C6 cross-family mapping and final
IECC source-review obligations therefore remain open.

The metadata tests compare all17 canonical cards with the current catalog, check the
source register and retained category limits, and verify labels preserve per-target
statuses and missing evidence without inferring availability. No rule mathematics,
expected envelope, scientific witness, capability card or conformance matrix changes.
The rules remain educational reference screening logic, not commissioned controls.

Validation: web lint,89 unit tests, vue-tsc, normal production build (including generated
type freshness and worker boundary checks), changed-file Prettier, authored length,
relative links and diff whitespace checks pass. The build retains existing large-chunk
warnings. No browser accessibility audit, timing acceptance or numerical runtime replay
was run for this metadata-only patch. Source review confirms semantic article/headings,
lists, links and loading/failure status messages remain present.

The fresh worktree initially lacked ignored WASM artifacts. The repository-root snapshot
was stale for current worker exports; its failed typecheck is retained. Build/typecheck
then used a read-only copy of `/tmp/oba-reset-main-margin-20261216/web/pkg`, pinned in
`receipt.json`, as a frontend compilation dependency only. This does not validate that
snapshot's kernel provenance or numerical behavior. No WASM source or worker changed.
Generated content provenance churn from the build was restored before commit; canonical
cards, matrix, source register and generated catalog bytes remain unchanged.
