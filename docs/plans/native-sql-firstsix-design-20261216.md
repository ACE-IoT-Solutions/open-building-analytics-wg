# Native SQL first-six AHU screening design

Status: design/inventory only; Root review required before implementation.
Base154369cc, branch workplan/native-sql-firstsix-20261216, isolated worktree
/tmp/oba-native-sql-firstsix-20261216. All six SQL capabilities remain NIM.
Rules are educational reference screening logic, not commissioned controls.

## Authority and exact evidence lanes

Profile openfdd-ahu-screening-postgres-16b34032-v1; upstream commit
16b34032255f76fc4ff527c094c1b63f6f7085bd. The cache HEAD name is not authority.
Root's independent Git-blob comparison binds all51 source members to that commit.
Portable archive ea349d2c6dd3de4706d824838f8e7c79576bf12d3a82eb9ed71ab7bca6416038
contains1057 members, including988 original evidence files and51 sources/license.
Checkpoint155fc32 is a SHA-256 abbreviation, not a Git commit.

| Source | Public card | Public vectors |
|---|---|---:|
| AHU-DUCTHI | openfdd.ahu-ducthi | 22 |
| AHU-SATDEV | openfdd.ahu-satdev | 27 |
| AHU-SIMUL | openfdd.ahu-simul | 30 |
| CMD-1 | openfdd.cmd-1 | 17 |
| DMP-1 | openfdd.dmp-1 | 31 |
| VLV-1 | openfdd.vlv-1 | 32 |

The public corpus is159. Private custody has183 records:163 original plus20
supplements, with four original PostgreSQL22003 refusals (179 successful records).
Keep these scopes separate; do not move private controls into public vectors to
inflate conformance counts. Additional controls:57 typed parameters,16 columns,
44 corrected typed/binding/clock/precedence controls. Preserve the latter's original
hand records and named Root-approved binding-code overlay.

The generated inventory checks all1057 archive member hashes/sizes, all51 original
source hashes, all183 private fixture triples, six public cards and all public vector
files. No SQL/oracle executed. The historical reproduction script is supporting
only: its final section WRITES EXPECTED FILES and must never run in production/tests.
No expected bytes, decimal strings, NULLs, source refusals or attribution change.

## Standalone target and boundary

New packages/sql/source_screening, installed import oba_ahu_screening_sql; modules
api.py, binding.py, transport.py, source.py, projection.sql, conformance.py and
__main__.py, each authored source below500 lines. Resources: exact six bindings/card
snapshots, verified upstream51 source members/license/manifests, and existing SQL
transport codec copied with source-hash ledger for standalone packaging. No import of
open_building_analytics.source_screening (its initializer imports the Python engine),
no Rust kernel, pandas dependency or checkout-only path.

The old15-ID packages/sql/openfdd_profile registry/bundle/dispatch remains unchanged.
Its source.py pattern for pinned renderer loading and reversible CTE instrumentation
may inform the new adapter; it must not register six more IDs in that registry.
Preserved upstream files may receive narrow manifest-bound vendor length exceptions;
authored code and the global500-line limit remain unchanged.

Proposed API:

```python
evaluate(rule_id, timestamps_utc, columns, parameters=None,
         *, screening_binding=None, dsn=None, root=None)
```

Plain UTC strings and explicitly admitted numeric clock coordinates use the existing
SQL microsecond codec. Columns are mapping-of-arrays. Return exactly profileId, raw,
confirmed, summary, sourceSummary. SQL diagnostics are separate; do not invent a
Source15 sourceExecution trace. CLI/harness DuckDB selection is explicitly unsupported.

## Availability and ordered transport admission

Before inspecting caller timestamps/columns/parameters/binding or DSN:

1. Require exact string membership in six canonical IDs, with no aliases/coercion.
2. Read selected SQL capability; require a string implemented/verified status. Actual
   NIM cards refuse immediately, even with poison payload/DSN objects.
3. Require each exact path packages/sql/source_screening/upstream/ plus its immutable original SQL template and immutable id/family,
   specVersion, sourceScreening pipeline, roles, parameters and procedural steps.
   JSON kinds must match, without bool/int coercion; inconsistent claims are invalid_card.
4. Verify fixed profile resources and source bundle before evaluation.

Then preserve native six-screen precedence: parameter mapping/unknown escaped keys/
defaults/types/ranges/source-wire underflow before binding; binding before clocks;
structural columns, lengths and equipment identity before timestamp traversal.
A malformed parameter must outrank a null binding. Explicitly mapped optional columns
must exist. Unbound extra columns cannot supply inferred proof or operands.

Binding has exactly equipmentId, sourceRoleColumns, resolvedProofProvenance. The
first/last are explicit nonempty strings; role mappings are identity bindings with
all required and only declared optional roles. Never infer resolved proof or equate
labels01 and1. Required column presence does not require all samples to be nonnull.

Cells retain existing typed normalization: finite native numbers become binary64;
bool/string/null/nonfinite/unrepresentable cells are missing. Parameters instead
refuse bool/string/null/nonfinite/unknown values. Clocks retain exact microseconds,
duplicate/order and ambiguous-f64 errors, without resampling, Python forward holds,
or plotting-coordinate restrictions. SQL codec reuse is restricted to transport;
no call to its forward_intervals or detector threshold helpers is allowed.

## Original SQL performs all science

All proof/fan/NULL branches, arithmetic/overflow, startup eligibility, raw predicates,
LEAD/EXTRACT holds, gap/streak rules, cumulative confirmation, no-run-proof suppression,
counters, status/reason and source summaries execute in PostgreSQL. No Python loop
computes flags, holds, startup eligibility, streaks, confirmation or summaries.

Python only validates/normalizes typed transport, selects declared defaults and
compiles original parameter literals. The existing one-way confirmation codec
(binary64 seconds/60 then original wire minutes*60), integer/numeric literal kind,
and original renderer's fixed startup frame compilation from pollSeconds are source
compiler/transport work. Actual window eligibility and confirmation remain SQL.
Compare these literal text/kind/precedence decisions against all57 frozen parameter
controls, including minimum-positive underflow before invalid binding. Pinned source
renderer use is restricted to the six IDs and declared placeholders; caller text can
never supply arithmetic expressions or SQL identifiers. The original replay script's
expected writers, hand-summary logic and historical filesystem paths are not reused.

Add timestamp_utc/raw_fault passthrough to final CTE where required. Removing only
those added fields must recover original CTE bytes. Preserve the complete original
summary SELECT unchanged inside a source_summary CTE. Projection reads original
ranked/final/rp results; no predicate/window/confirmation expression is replaced.
Capture original query/CTE/projected SQL hashes and reversible-source assertions.

DUCTHI/CMD activeSeconds equals held coverage and sourceSummary has exactly three
members, without activeHours. Other four use original proof_active/rp.no_run_proof
and four members. SQL status priority: empty/no_data, source_no_run_proof,
no_active_time, then fault iff suppressed fault seconds>0, otherwise pass.
No5-percent floor, quality normalization or physical healthy-equipment inference.
Common seconds derive from pre-hour SQL totals, not rounded source hour strings.
Source NUMERIC scale/text and NULL come directly from PostgreSQL; empty grouping is
null. Python may encode DB values/Decimal strings but may not calculate a result.
Only SATDEV has the original600-second nominal startup ROWS bank. Long gaps break
confirmation but not startup ROWS history; eligible holds include exactly3600s and
last hold is zero. Confirmation is retrospective, not streaming.

## Runtime ownership and dispatch

Qualify on Root's PostgreSQL17.12 at127.0.0.1:55432. Runtime follows the existing major17
requirement and records exact server version. No connection before card gate and
ordered transport admission. Wire underflow must remain a parameter refusal without
requiring DB connectivity. Each call owns its connection/transaction and only TEMP
history ON COMMIT DROP. Use safe whitelisted identifiers and bound row parameters,
SET LOCAL UTC/UTF8/search_path=pg_temp,pg_catalog/statement timeout, and rollback+
close on every path. No persistent DB writes, global settings or cluster resets.
Preserve22003 as source_execution_error/source_arithmetic_overflow, never success.

Add harness/source_screening.py and explicit pipeline.sourceScreening dispatch before
canonical CSV/SQL stages. Pass screeningBinding/pollSeconds literally. Compare all
five fields exactly, including binary64 kinds and decimal string/NULL shape.
No fallback to Source15, canonical stages or P/R kernels. Admitted DuckDB requests
fail unsupported_engine before data/DSN; NIM availability still has first priority.

Existing harness opens PG for runtime version before selecting cards: the six-ID
route must select/validate capability/card first and defer connection until admitted
execution. Prove NIM/bad-card selectors never touch DSN. Preserve old15/canonical
behavior. Matrix engine requirements must recognize only this exact six-card profile
as PG-only; do not fabricate DuckDB coverage. Actual statuses/reports stay unchanged.

## Verification after Root approval

Build portable archive plus wheel/sdist with new target, SQL codec resources, exact six
card/profile snapshots, original51 source members/license/manifests and fixture data.
Run extracted/installed artifacts outside checkouts with PYTHONPATH cleared and unique
environments. Physical admitted/NIM/bad-card variants stay outside the real source.

Required lanes:159 public cases;183 private records (four refusals and20 supplements
kept distinct);57 parameter,16 column,44 corrected typed controls. Any plotting-only
control keeps its original interface scope and cannot be relabelled an exact API
refusal. Verify every original hash before/after. Prove all six literal kinds/source
CTE reversibility/summary shape; malformed/unknown/NIM/bad-card/source tamper before
payload/DSN; admitted DuckDB refusal; no permanent DB objects after errors.

Run transport lint/types, relevant SQL tests, dedicated/ordinary harness conformance
under external admission overlay and extracted standalone full-corpus execution on
PG17.12. No oracle writers, expected changes, source schema/card promotions, unrelated
SDK recuts or timing runs. Coordinate heavy work around RESET quiet lease.
Implementation starts only after Root reviews this design.

Root review correction: each SQL implementation.path identifies its exact original
SQL template, not api.py. The teaching code tab therefore shows native SQL science.
api.py remains Python transport only. Positive overlays use per-rule template paths;
real six cards remain NIM/pathnull. No source template or expected output changes.
