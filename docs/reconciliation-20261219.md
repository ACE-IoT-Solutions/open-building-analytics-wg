# Local history reconciliation — 19 December 2026

The primary checkout and retained integration checkout now share one history through a two-parent merge. This consolidates existing work; it does not complete the wider workplans or grant new numerical qualification.

## Preserved inputs

| History | Original tip | Safety branch |
|---|---|---|
| Primary sensor branch | `cc55075b4` | `reconcile/primary-before-20261219` |
| Integration branch | `441ed3c54` | `reconcile/integration-before-20261219` |
| Common ancestor | `cdd1f9385` | Retained in both histories |

The original tips had 115 and 185 unique commits respectively. A merge preserves both histories without rewriting either. The reconciliation branch is `reconcile/workplans-20261219`; no new worktree was created. The original integration branch remains at its original tip for historical artifact/source references.

## Scope and conflict decisions

A Git-tree/index comparison checked every path changed on only one side:

- 2,541 primary-only changed paths preserved exactly, including sensor draft code and evidence.
- 15,368 integration-only changed paths preserved exactly.
- 853 paths changed on both sides; only five had differing final content.
- No one-sided change was lost.

There were four text conflicts. The fifth differing overlap, `conformance/provenance.py`, merged automatically to the integration version, which contains the later SQL provenance additions.

| Conflict | Resolution |
|---|---|
| Sensor runtime handoff README | Keep integration's superset, including its independent saved-archive review paragraph. |
| R source manifest | Keep integration's hashes matching the later VPACC card metadata. Runtime R bodies on the two tips were already identical. |
| R catalog tests | Keep integration's 121-card expectations, condenser-water unavailable cases and admitted/staged RESET handling. The primary version had older 118-card expectations. |
| File-length checker | Keep integration's existing generated-data checks and add two exact-path/hash exceptions for inherited sensor role data and a machine-generated portable archive inventory. |

The incoming sensor package remains a draft: its initializer exports no API and its admission metadata remains empty. No default dispatch, availability card, golden vector, numerical implementation or current conformance report was promoted or rewritten.

Historical source/log/patch evidence retains its original bytes, including recorded whitespace. A whole-merge whitespace check consequently reports inherited evidence whitespace; the maintained-source whitespace check passes. Those historical files were not reformatted to conceal the warnings.

## Checks

- All four conflicts resolved; no unmerged index entries.
- Exact Git blob/mode preservation for every one-sided changed path from both parents.
- Incoming sensor Python: Ruff passes; all 29 files already formatted.
- Maintained Python typing: zero errors, 13 configured ignored diagnostics.
- All 1,027 listed R source/card/resource hashes match the merged files.
- Reconciliation length-checker change: Ruff passes.
- Full authored-file length check passes after the two explicit data exemptions.
- Relative Markdown links resolve.
- Maintained-source whitespace check passes.

The maintained typing command performed its normal uv editable-workspace synchronization. It did not execute numerical rule campaigns. Existing standalone wheels and saved qualification results are retained at their original source epochs; this merge does not label them current.

Full numerical conformance, remote CI, package publication and deployment are outside this reconciliation step. The previously reported stale/missing qualification remains a separate recovery item. The overall implementation goal remains paused except for this explicitly requested reconciliation.

## Checkout handling

After the merge, the primary checkout is fast-forwarded to the reconciliation commit. Its untracked `docs/reports/` files are preserved. The retained integration checkout stays available for the local preview and retained build/runtime material. No worktree or branch containing unique work is deleted, and no remote is changed.
