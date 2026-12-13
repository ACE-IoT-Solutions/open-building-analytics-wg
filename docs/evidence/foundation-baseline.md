# Foundation baseline and cleanup evidence

On 2026-12-13, before moves, `uv run pytest -q` completed with **92 passed, 1 skipped**.
The workplan's 62-test figure was outdated. Both existing test trees were collected.

The four flat modules were compared with their nested counterparts. They are not interchangeable:

- Cooling valve: sample-count persistence versus DatetimeIndex elapsed-duration filtering;
  `valve_closed_threshold` versus `valve_command_threshold`, different input binding defaults.
- MAT sensor: flat absolute-envelope tests and sample persistence versus nested operating checks,
  elapsed-duration behavior and richer configurable bindings.
- OA damper: flat damper variation / inferred mixed-air behavior versus nested economizer
  applicability, OA command threshold and direct MAT/RAT difference.
- VAV reheat: strict `>` temperature rise versus nested `>=`; airflow defaults 100 versus 50 CFM;
  sample-count persistence versus elapsed-duration filtering, and different command binding names.

To avoid silently losing algorithms, the four flat modules were moved under
`packages/python/src/open_building_analytics/legacy/rules/historical/`. The legacy rules namespace
exports aliases for existing callers. Nested modules remain unchanged except canonical import
paths and formatting. These distinct historical algorithms are excluded from SI conformance.
The old `open_building_analytics_wg` namespace remains a compatibility entry point.

The two test trees now live together in packages/python/tests/legacy; nested-tree tests use unique
names. Five untracked draft reports were preserved under docs/legacy with the requested review
header. Original README and agent instructions are also preserved there.

Git review and publication are separate outstanding steps: this local implementation does not
squash-merge the legacy branch, reserve package names, or certify source review by a second person.

Post-move verification: `uv run pytest -q` still returned **92 passed, 1 skipped** before new core
tests were added. Legacy Ruff lint and formatting pass. `check_file_length.py` and
`check_links.py` pass on authored material; historical evidence documents are explicitly exempt
from rewriting. `uv build --package open-building-analytics` successfully built a source archive
and wheel from that archive; inspecting the wheel proved all three canonical cards were bundled.

F2 is extended only for currently implemented languages: Python, Rust, SQL, cards, web and
conformance jobs are present. R/Axon/CDL jobs still need to land with their runtimes. CI execution,
remote branch decisions, actual Pages deployment, owner approval of license choices and F4's final
post-slice contributor review remain to be verified by their owning packages.

Additional compatibility audit found direct historical flat-module import paths and shared model
identity needed explicit aliases. The old namespace now aliases canonical modules, avoiding duplicate
Pydantic class identities and preserving all four direct flat imports. Five focused checks cover
these compatibility requirements; the resulting legacy suite is97 passed,1 skipped.

Final dotted-import audit also preserves direct package attributes after importing old submodules.
Six focused compatibility checks now pass; the legacy suite contains98passing tests and1skip.
