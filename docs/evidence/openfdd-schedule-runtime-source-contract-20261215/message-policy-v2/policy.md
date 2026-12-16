# Normative message closure v2

This additive source-only policy closes the proposed adapter's message catalog. It changes
no scientific rule, source pin, accepted clock/proof/unit domain, frozen request, frozen
expectation, or original blind archive. The source profile remains
`openfdd-schedule-runtime-pg17.12-source-v1`; the message policy version is
`openfdd-schedule-runtime-message-policy-v2`. No oracle or candidate output informed it.

catalog.json is normative for every adapter rejection. Each entry's code is a catalog
identifier for implementers and is not an extra public JSON field. Return its exact kind
and exact message, including capitalization, spaces and final punctuation. Messages have
no interpolation, user value, exception suffix, newline, translated English or engine text.
Only the path template interpolates. Escape each object-key token per RFC6901 (`~` to `~0`,
then `/` to `~1`); indexes are nonnegative base10 integers without leading zeros. An unknown
equipment member uses request.unknown_member at `/equipment/{member}` as its condition
specifies; the same code's top-level path is `/{member}`. Missing nested equipment fields
use their field-specific binding entry. This policy supplies wording, not new validation.

Validation phases and first-error selection remain the original closed contract and
expanded ingress addendum: strict JSON decoding; root/key/profile/rule shape; equipment;
timestamps; columns/cells; params; pollSeconds; source execution. Root validation checks
object, unknown top-level members in lexical order, required top-level members in contract
field order, then profile and rule identity. Equipment checks object, unknown members in
lexical order, then id/kind/siteId/bindingWitness. Check timestamp array shape/emptiness,
then each index's instant validity and ordering. Visit columns and params in lexical key
order; a column's known-name/array/length checks precede its cells in index order. Booleans
are never numeric values. No global error collection or later-phase overwrite is allowed.

The failure response is exactly `{profile,ruleId,error}` and error is exactly
`{kind,path,message}`. profile is the known source-profile constant. ruleId echoes a supplied
string, including an unknown string; absent or nonstring ruleId becomes null. Do not add
catalog code, SQLSTATE, reason, exception, detail, stack, logs or diagnostic members to this
closed public response. No partial summary or trace accompanies a failure.

Successful response identities/keys and null branches remain those in contract.md.
Timestamp strings in the trace echo the admitted request strings, including extra zero
fractional tails. Booleans, nulls, identity strings, error paths and error strings compare
exactly. JSON object-key order, insignificant JSON whitespace and choice of JSON string
escape notation are not comparison fields. Numeric summaries retain the fixed case's
numeric tolerance; message policy does not change arithmetic or round outputs.

For an actual governing source failure, public kind is `source_execution`, path is empty
and message is exactly `Source execution failed.` This is a stable adapter explanation,
not a translated PostgreSQL error. Source success must never be replaced by that error
because a candidate lacks a path. Such a refusal fails profile support and comparison.

Record actual SQLSTATE and source primary/detail/hint text only in a separate private
review diagnostic artifact or log, outside public JSON and stdout response framing. A
SQLSTATE, when available from the actual server or an explicit pinned source mapping, is
its exact five-character ASCII code; do not rewrite or guess it. If unavailable, record
null in diagnostics. Engine exception text is diagnostic and never an expected adapter
message. Review actual source SQLSTATE/exception evidence separately when source receipts
exist; null diagnostics are not a claim of exception equivalence. This source-only policy
neither executes PostgreSQL nor invents pending source-probe outcomes or error strings.

The first525 requests/answers and original28 files are immutable. Catalog consistency is
checked across all130 frozen adapter refusals. There is no disagreement and no expectation
erratum is needed. A future disagreement must retain the first bytes and add an explicit
versioned erratum identifying the normative policy change; never replace an answer from
candidate output. This document contains no case mapping, hand annotation or oracle value.
