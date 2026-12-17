# Additive CHW-1 grouping and sorting contract

Root approved this extension after reviewing `99e40d65`. Original35 hand files,
source pins, freeze and first source-only group/sort witnesses remain byte-exact.
No upstream or candidate evaluation occurs in this amendment.

S3 explicitly specifies one equipment and errors for out-of-order/duplicate clocks.
The strict facade remains, but cannot alone qualify the SQL's broader behavior.
Both interfaces therefore require native conformance and actual SDK qualification:

1. **Strict S3 facade:** one physically qualified equipment, strictly increasing
   unique UTC microsecond observations. No silent grouping or reordering.
2. **Named history adapter:** explicit per-source-identity physical bindings,
   interleaved/out-of-order rows, group by exact source key and sort unique clocks
   within each group. Every complete group has isolated proof/startup/confirmation/
   aggregate state. The same internal fold serves both; no detector/output cache.

Proposed APIs: Python `chw_low_delta.evaluate_history_exact` and Rust
`chw_low_delta::evaluate_history_raw`, selecting the fixed CHW profile implicitly.
Poll and original source tuners are shared across the entire batch, exactly one
rendered SQL statement. Per-equipment overrides are not silently introduced.

## Source labels and qualified physical references

Every observed source label requires exactly one explicit binding to a nonblank
qualified physical equipment/site/loop reference and role/unit provenance.
Duplicate bindings refuse. Unobserved valid bindings produce no phantom results.
State is keyed by SOURCE label, not physical name, inferred feeder or model alias.
Explicit labels mapped to the same physical reference still remain separate source
groups. No live kernel infers topology or commissioning context.

Labels are exact text or NULL. No trimming, case folding, Unicode normalization,
numeric-to-text coercion or JSON-object-key coercion is allowed. NUL is refused
because PostgreSQL text cannot store it (existing pinned type witness). Empty
text is allowed with explicit binding. NULL is distinct from text `"null"`; both
require separate nonblank hardware references. Anonymous source groups are not
dropped, renamed or merged. This distinction does not claim NULL identifies real
hardware without its separate binding.

Original SQL's NULL correlation must remain exact: the scalar subquery predicate
`rpx.equipment_id = final.equipment_id` does not match a NULL group to its own rp.
Thus the no-proof override does NOT apply to that group. With pump1 and resolved
status all NULL, it returns fault0,covered1500s,active0,pct0. The same history with
ordinary/empty TEXT keys matches rp and returns NULL fault/pct and covered/active0.
A native dict lookup of None followed by the normal override would be incorrect.

## Ordering, complete outputs and atomic failures

Clock uniqueness is per group. Equal clocks on different equipment are valid;
within-group duplicates remain an ambiguous-source exclusion and canonical refusal.
Sorting belongs only to the named adapter; the strict facade still errors. Any
irrelevant-column projection and optional-unbound NULL filling are explicit adapter
policies, not magnitude inference or cell coercion.

Batch response proposal: `{profileId, aggregates:[complete five-field record,…]}`.
No observed rows means an empty list, even with unused bindings. Every observed
group appears exactly once with its exact nullable/empty source identity and all
four exact decimal-string/null metrics. Source SQL has no final ORDER BY: compare
the complete typed group set. Canonical serialization order is NULL first, then
exact Unicode-scalar text order, explicitly a serialization convention rather than
claimed SQL order. No global sum replaces per-equipment outputs. The separate
strict single response can retain its equipmentId/aggregate/null facade shape.

Validate complete admission before publishing output. Eligible source arithmetic
failure in any group fails the entire batch, matching statement atomicity; no
successful prefix escapes. Do not guess precedence among multiple different source
errors. Freeze only proven priority controls before further error contracts.

## Independent control and source clarifications

Additional hand cases cover interleaved/reversed groups, simultaneous cross-group
clocks, missing-proof isolation, late-start/gap isolation, unused bindings, exact
empty/text labels, NULL/empty/ordinary missing-resolved-proof correlation and atomic
overflow. Existing source grouping/sorting controls become actual planned adapter
goldens, not merely source probes. Future transport tests must reject missing/
duplicate bindings and within-group clock duplicates without rejecting simultaneous
cross-equipment samples. Diagnostic ABI remains pending explicit review.

The overflow distinction is preserved: extreme subtraction operands on startup
rows0/1 must remain unevaluated in the original lazy CASE; an eligible row2 must
raise a whole-statement source error. Do not reinterpret both as failures or both
as safe rows. Kind catalogs also differ: SQL registry advertises chiller/chwPlant,
tuning catalog and pandas CookbookRule advertise chiller. Template itself does
not test equipment kind; pandas resolves CHW_PLANT/CHILLER stamps to chiller.
Preserve raw catalog membership and explicit normalization context, not an invented
universal kind match. Physical admission still requires a qualified water loop.

After arithmetic/domain review, original renderer/SELECT probes compare complete
group sets and every first error. Both native interfaces then need independent
Python/Rust conformance plus installed/extracted artifacts. Separate history schema,
membership interface tags, runner counts and Level1 display must identify this
added behavior. All availability remains NIM; original35 expected bytes and live
OA/fixed-six/schema/card sources remain unchanged.
