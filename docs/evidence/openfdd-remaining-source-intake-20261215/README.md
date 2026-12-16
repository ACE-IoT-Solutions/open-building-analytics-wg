# Open-FDD remaining62: frozen source intake

This packet freezes the source witnesses and authoring boundaries for C3's62 remaining
Open-FDD registry entries at `16b34032255f76fc4ff527c094c1b63f6f7085bd`.
It is source intake, not completion of C3, a candidate implementation, a golden corpus,
a capability promotion, a physical binding approval or independent numerical verification.
Educational reference screening logic is not commissioned controls or a compliance claim.

The starting repository commit is `b9de56c07fea7da4987202f4473b0ff86eefc70d`:
110 cards overall,27 authored Open-FDD cards,89 pinned upstream entries and62 remaining.
Existing card `openfdd.fc13` explicitly maps to registry `FC13-SAT-HIGH`; a slug-only
subtraction incorrectly reports63. All original cards, vectors, registry and runtime
implementations remain unchanged. No generated draft is promoted to a placeholder card.

## Inspecting the contracts

- [inventory.json](inventory.json) closes the exact89 =27 +62 registry partition.
- [clusters.md](clusters.md) and [clusters.json](clusters.json) partition62 IDs into57
  deliberately narrow review clusters with prospective handcases and physical binding gates.
- `contracts/<id>.json` freezes the full registry object, original notebook math variant,
  renderer tuning locator, SQL line indexes, output meaning, actual SQL input units,
  declared-versus-referenced role differences and actual pandas compute registration/function
  locators. Line numbers are1-based against the preserved exact source bytes.
- `tuning/<id>.json` preserves each original renderer tuner object separately. Registry
  parameters are not assumed interchangeable with renderer names, units or exposed controls.
- [role-bindings.json](role-bindings.json) preserves the selected upstream vocabulary
  objects, including ontology patterns. These are source vocabulary, not reviewed site bindings.
- [source-pins.json](source-pins.json) pins108 original readable MIT members, including62
  PostgreSQL templates, original registry/math, renderer, runtime defaults, pandas functions,
  common gate/summary modules, source unit/role data and known-difference disclosures.
- [divergences.md](divergences.md) identifies known source disagreements and review limits.
- [audit.py](audit.py) verifies closure, source/member and frozen-packet hashes, exact source
  bytes against an optional existing upstream Git repository, role and compute locators,
  and preservation of the existing runtime/card/vector trees.

`upstream/` is preserved original MIT source, with its original LICENSE. Some members
exceed500 lines because rewriting them would destroy the frozen witness. Authored files
stay below500 lines. Machine projections remain explicitly source-derived metadata;
original OBA explanations are CC BY4.0. Nothing reproduces licensed ASHRAE text.
No upstream Python, renderer, cookbook or notebook code was imported or executed. Literal
registry/math extraction and Python AST inspection are read-only source analysis. No
SQL probe or source output was used to generate expected values.

## Source precedence and scope

The original PostgreSQL SELECT template is the primary prospective screening contract.
Its named gates, CASE ordering, NULL branches, source arithmetic, aggregation and output
columns remain inspectable in full. Notebook prose/math and pandas compute bodies are
separate witnesses. The source-line arrays are navigation indexes, not executable logic
or a statement that every matching line is a complete semantic slice. Read each complete
SQL template and its helper/renderer paths before deriving any predicate.

Per-ID `undeclaredSqlRoles` deliberately records SQL references absent from registry
required/optional lists. Optional-role absence, missing column, all-NULL column and
NULL row are distinct. An adapter must decide how absent columns are represented and
report any source-runner rewrite explicitly. A role vocabulary match does not resolve
sensor placement, source-unit ingestion or cross-equipment ownership. Empty required
lists do not establish that a rule can evaluate with no data.

Review source role units first: damper/valve/speed are normally percent, start/stop proof
is boolean, absolute temperature is Celsius, temperature difference is K/delta Celsius,
pressure Pa and flow L/s. Source utility kWh/kW remain disclosed source conventions.
The original renderer converts some percent tuners/commands to fraction expressions;
never guess a conversion from value magnitude. Preserve Decimal half-up six-decimal
literal routes, fixed safeguards and the distinction between registry defaults and
`sql/fdd/tuning_catalog.json` controls. A future SI card must explicitly document any
unit adapter rather than change the primary predicate silently.

Most ordinary diagnostic templates integrate eligible forward sample holds, exclude the
last sample's nonexistent interval and gaps over MAX_GAP_HOURS, and confirm using a
current-inclusive prefix of held seconds. That is a navigation observation, not a universal
policy: sensor silence, elapsed flatline windows, sequential VAV-4 sustain/confirm,
SHORT-CYCLE duties, aggregate-only FCU cases, distribution/baseline rules and SQL-only
analytics require their own contracts. Read the exact per-ID timing lines. Source
covered/active time is not generally sensor coverage or physical assessment time.

Source weather inputs need passive provenance, variable identity, timestamp and cadence
custody. Where templates explicitly implement bounded per-variable as-of joins, test
precedence and exact age cutoffs. Do not assume that every weather rule has that same
join: the CW rules and input preparation require individual review. Related-equipment
roles and derived satisfaction flags require caller-supplied, evidenced topology.
No network weather fetching or implicit property derivation is authorized by these inputs.

## Required next work, in order

1. Have an independent source reviewer read one57-cluster batch at a time, including the
   full SQL, renderer controls, notebook variant and pandas helper path. Resolve role,
   equipment, missingness, gate, weather and output questions listed in clusters.md.
   Write an explicit per-ID adoption/difference decision; do not label all83 twins equal.
2. Hand-author fixed inputs and expected arithmetic before running any query or native
   candidate. Every diagnostic ID needs the seven minimum vector kinds from S5, plus
   the cluster-specific cases. Add exact-boundary triplets for every consumed parameter,
   default/override/unused-control cases, missing versus absent role controls, proof
   priority conflicts, signed deltas, zero denominators, UTC and equipment isolation,
   confirmation/startup edges, gaps/duplicates and end-of-window behavior as applicable.
3. Keep six SQL-only outputs typed: sample statistics, elapsed comfort share, elapsed
   comfort rollup, commanded runtime, monthly billing proxy and interval MAE proxy.
   Do not invent fault verdicts for summary-only fields or treat720h utility proxies as
   elapsed measured fault duration. Derive scalar hand expectations independently.
4. Freeze and hash authored input bytes, expectations and arithmetic explanation; obtain
   independent peer arithmetic/physical review. Only then compare the original SELECT
   using owned PostgreSQL and a pinned input/renderer representation, preserving refusals
   and disagreements. A source result is comparison evidence, never expected generation.
   If used, the owned DSN is `postgresql://acedrew@127.0.0.1:55432/postgres`; use read-only
   original SELECTs and owned TEMP transaction inputs. No database was used for this packet.
5. Author original notes/card/math/diagrams and hand-written native candidates per accepted
   batch. Preserve original110 cards and all old vectors; candidate/kernel reuse requires
   an actual shared contract, not this inventory grouping. Review CDL expressibility
   separately for procedural and aggregate outputs. Admit each language only after its
   real lint/types/tests/conformance and original source comparison receipts.
6. Complete the89-SQL/83-pandas comparison ledger, all six SQL-only analytics decisions,
   per-rule source caveats and current capability/page receipts. C3 remains open until
   its89 card/page and differential acceptance criteria actually hold.

## Workplan cross-links and validation

This is preparatory evidence for [C3.1–4](../../plans/02-rule-catalog.md#c3--open-fdd-catalog),
[the registry inventory](../../plans/rule-inventory.md#open-fdd-510-openfdd-89-rules),
PY3/SQL3 in [workstream04](../../plans/04-python-rust-sql.md), and the wider-language
Open-FDD obligations in [workstream05](../../plans/05-r-axon-cdl.md).
The [257-feature audit](../plan-verification-20261215/02-rule-catalog.md) is historical:
its21-card/68-missing C3 count predates the27-card source baseline used here.
No historical ledger checkbox or public claim is changed by this packet.

Run `python docs/evidence/openfdd-remaining-source-intake-20261215/audit.py`.
Add `--repo /path/to/open-fdd` for exact original-Git byte verification without checkout,
imports, renderer execution or database access. The saved audit receipt records the
actual commands and results; no language implementation was touched.
`--check-custody` additionally checks the original intake worktree against the starting
commit. Later admitted implementation work is expected to change those trees; use the
frozen intake receipt as preservation evidence after integration instead of treating
all later authorized edits as a source-packet failure.
