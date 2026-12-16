# Normative NUMBER versus STRING admission closure v3

This is an additive clarification of the existing source profile and message-policy-v2.
It changes no source pin, frozen request/expectation, v1/v2 archive or public error shape.
Preserve original NUMBER lexemes until admission; a host JSON decoder that has already
rounded a nonzero token to zero cannot establish that the original token was admissible.
“Representable as float8” means acceptable finite rounding under the pinned float8 input
route, not exact equality of the decimal rational and a binary fraction.

## History cells

For every NUMBER-valued history cell, including numeric occupancy, perform the existing
finite-PostgreSQL-float8 admission check on the original token. Overflow to infinity and
nonzero underflow-to-zero are both outside that domain. Return message-policy-v2 code
cell.numeric: kind `value`, path `/columns/{role}/{index}`, exact message
`Numeric role cells must be finite float8 numbers or null.` This is an adapter refusal
in the columns/cells phase, before source execution; do not convert it to source_execution.

An exact zero NUMBER is admitted, including negative zero; preserve its original decimal
witness/sign for the source input route. A finite nonzero subnormal float8 result is
admitted, even if the platform conversion reports ERANGE. Rounding a nonzero decimal to a
finite nonzero float8 is allowed; rounding it to zero is not. Do not reject all subnormals,
flush them to zero, clip them to the smallest normal, or infer units from their magnitude.
Later source arithmetic and NULL branches retain their original semantics.

## Strings and JSON syntax

Only occupancy_status permits STRING cells. Its strings stay strings and enter the
original SQL `fdd.try_double`/label route; do not apply NUMBER admission to their text.
That helper catches invalid_text_representation and numeric_value_out_of_range and returns
NULL. An overflowing or underflowing numeric-looking occupancy STRING therefore remains
an admitted non-null occupancy string whose helper conversion may return NULL. Explicit
NaN/signed-Infinity occupancy strings use the pinned parser/comparison rules. This is not
permission for nonfinite NUMBER cells, and a helper-caught error is not source_execution.
Other role strings use cell.numeric; parameter strings use parameter.value. Invalid
occupancy JSON types use cell.occupancy. Bare NaN/Infinity tokens are not strict JSON and
fail json.syntax before any field phase. No new case verdict is specified here.

## Parameters and pollSeconds are a distinct source route

The original contract describes history cells as float8-representable, but describes
parameters as finite numeric controls within registry bounds. Preserve that distinction:
NUMBER controls follow the pinned renderer's JSON/float route, then finite/range checks;
they do not undergo the history text-to-float8 admission check. Overflow/nonfinite control
results fail parameter.value at `/params/{parameter}` in the parameter phase. Underflow
that becomes finite zero is range-checked as zero: it is allowed only when that control's
inclusive range contains zero; otherwise it fails parameter.value. A representable
subnormal is range-checked normally. Do not add a history underflow rejection to parameters
or perform exact-decimal bounds in place of the pinned float-control route. Signed zero
is numeric zero for these checks; its eventual literal formatting follows the pinned
renderer, including its integer-literal route. Booleans and strings remain disallowed.
Subsequent renderer conversions remain source arithmetic; this clarification adds no
post-operation underflow gate.

parameter.value retains exact message `Parameter must be a finite number within its
inclusive registry range.` The independently validated pollSeconds NUMBER likewise uses
its finite float-control route and minimum1: overflow/nonfinite, zero (including a value
rounded to zero), and values below1 fail poll.value at `/pollSeconds` in the final adapter
phase. Its exact message remains `pollSeconds must be a finite number at least 1.`
First-error phase order, unknown-key checks and RFC6901 escaping remain message-policy-v2.
Source execution errors remain reserved for an actual governing source failure after
admission, with its existing stable public message and separate private SQLSTATE details.

## Pinned authority and contradiction check

PostgreSQL REL_17_12 commit `702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85`, float.c
lines456–485, explicitly tolerates nonzero denormalized results but handles a real range
failure when `val == 0.0 || val >= HUGE_VAL || val <= -HUGE_VAL`. Its enum is
ERRCODE_NUMERIC_VALUE_OUT_OF_RANGE. Exact original slices/full hashes and COPYRIGHT are
already in expanded-freeze/platform-witnesses; no host-language implementation is authority.
Original Open-FDD commit `16b34032255f76fc4ff527c094c1b63f6f7085bd`, render_rule.py
lines161–169 and240–250, supplies JSON-decoded finite numeric control/range validation.
The source helper authority is postgres_helpers.sql lines3–11. Read these distinct paths;
a renderer control is not a typed history-cell text cast.

The original contract, ingress addendum and message-policy-v2 neither authorize lossy
history underflow admission nor require PostgreSQL text casts for float controls. No
frozen refusal disagrees with this interpretation; no expectation or message erratum is
needed. Any implementation that admitted a nonzero history NUMBER after losing its token
is corrected by preserving lexical custody, not by rewriting a hand expectation. This
source-only clarification contains no case mapping, candidate result or oracle output.
