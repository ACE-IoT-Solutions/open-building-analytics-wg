# Equipment discovery verification — 2026-12-21

The first portal consumer of the KG replaces raw equipment spellings with canonical
discovery concepts. The implementation is on `feature/kg-equipment-discovery-20261221`.
This report describes a local build; it does not record a Pages deployment.

## Visible behavior

- `ahu` and `air-handling-unit` resolve to one **Air handling unit (AHU)** option.
- Multi-zone VAV, single-zone VAV and single-duct hydronic AHUs remain distinct
  narrower concepts. Selecting one includes generic AHU cards and excludes siblings.
- `heatpump` and `heat-pump` share one option without assuming packaged equipment.
- Equipment, systems/loops, spaces and opaque source scopes have separate groups.
- The selected concept explains its source names and mapping basis.
- Catalog cards show preferred equipment labels; search recognizes explicit aliases.

The map covers all 21 current source labels using 20 concepts, including the
terminal-unit grouping. AHU returns 106 cards; single-zone VAV AHU returns 63;
heat pump returns eight. Original cards and their source labels remain unchanged.

Visual evidence: [AHU discovery](2026-12-21-equipment-discovery/discovery.png),
[light theme](2026-12-21-equipment-discovery/light.png),
[dark theme](2026-12-21-equipment-discovery/dark.png),
[mobile layout](2026-12-21-equipment-discovery/mobile.png).

## Verification

| Check | Result |
| --- | --- |
| KG, equipment model and catalog Python tests | 106 passed |
| Other catalog consumers and source-asset contracts | 30 passed |
| Equipment tests after RDF newline normalization | 15 passed |
| Frontend unit tests | 256 passed |
| Python type checking | Zero errors; 13 existing ignored diagnostics |
| Frontend type checking, ESLint and formatting | Passed |
| Changed Python Ruff checks | Passed |
| Documentation relative links | Passed |
| Production build and domain boundary | Passed |
| Complete production browser suite | 360 passed in 11.6 minutes |
| Mounted-path machine assets | Passed |
| Production RDF | All 127 card documents linked to declared concepts |
| Python native conformance | All 97 current rule reports reused; no evaluator changes |
| Eight SZVAV/OA/CHW/CW native profile reports | Refreshed through normal runners; case results unchanged |

The complete browser suite passed against the finished production build with an
owned test server. It includes all five discovery tests and eight existing library
tests, both themes, mobile overflow, keyboard access and serious/critical accessibility
checks. The actual WASM worker passed 1,005 independent vectors; its warm 2,000-sample
p95 was 0.40 ms on this local Mac. This is local regression evidence, not remote CI.

## Boundaries and remaining work

The JSON and RDF exports describe document subjects and discovery relationships.
They do not qualify equipment instances, resolve points or assert site applicability.
KG1 domain review, role migration and the graph explorer remain pending.

The catalog retains existing stale evidence where native implementation receipts
need refresh: four Rust rule reports and 97 SQL rule reports. No receipt was
restamped to make it green. This metadata feature changes no evaluator or vector.

The repository-wide file-length check still reports the preexisting, untracked
`docs/reports/worktree-triage-20261219/worktrees.json` inventory (1,211 lines).
All authored files added or changed for this feature are below 500 lines.
No new worktree was created; existing report directories and the postponed Rust
checkout were preserved.

See [the discovery model and contract](../kb/equipment-discovery.md).
