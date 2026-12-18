# Owned CSV transport v1 — unexecuted contract, not an upstream CSV oracle

The original pandas rule entry accepts resolved frames and original SQL accepts
three typed relations; neither is an authoritative general CSV parser. This
public CSV carrier therefore has its own explicit transport identity,
openfdd-sensor-tagged-csv-v1. It maps losslessly to the public JSON plain values
and does not claim equivalence to pandas.read_csv inference, source NF HTTP,
or arbitrary Python dataframe carriers. Scientific policies remain unchanged.
No candidate CSV parser or original evaluator has run.

Common framing: strict scalar UTF-8 with no automatic BOM stripping; comma,
doublequote, CRLF/LF, embedded quoted newlines and doubled quotes follow Python
csv.reader's default strict=False dialect. Freeze permissive quote/trailing-field
corners before a native scanner is accepted. A field cap131072 Unicode scalar
characters is a declared CSV resource policy (matching Python's default), not a
limit on the native typed scientific API. No silent lower cap. Empty/duplicate
headers, missing/extra row fields or malformed cell tokens return atomic
invalid_input with escaped original header/row pointer. Unknown roles remain
unknown roles and follow the selected source outcome, not a guessed alias.

Cells use tagged-json-cell-v1, avoiding inference: an empty CSV field is null;
otherwise the field contains exactly one JSON scalar or an explicit binary64/
integer/decimal tagged scalar. Numeric decimal lexemes and -0 survive to owned
conversion; true/false are Booleans and a JSON quoted string stays a string.
An empty STRING is a CSV field whose decoded content is the JSON token"";
it is not confused with an empty/null CSV field. JSON-string escapes preserve
NUL/codepoints and do not dispatch caller methods. A nonfinite DOUBLE uses its
explicit bit tag. A complete JSON object is allowed only as a recognized scalar
tag; arbitrary structures in cells are invalid_input. This is deliberate type
transport, not an invented new scientific number parser.

## Pandas carrier

Configuration is {transportPolicyId, requestTemplate, indexColumn}. The template
is the exact public request with one frame, all binding/context/params/units/
limits/series metadata and declared column dtypes; its data arrays/index values
are empty. indexColumn names a reserved CSV header (e.g. __index), distinct from
all data headers. Every other header maps exactly to its source column name;
column order is preserved. No role or point identity is inferred from position.
For a datetime index, its cell is an exact signed64 decimal tick token in the
template storage unit; null represents NaT explicitly. For non-datetime index,
plain scalar labels retain the declared int64/float64/object label storage.
Do not parse tick tokens through binary64. Source clock errors/NaT behavior
remain a separate declared domain, not fabricated regular UTC cadence.

A header-only CSV produces one empty frame (which can cause source missing-role
skip). It is different from the JSON empty frames batch. Multiple equipment
frames use the JSON batch or separate CSV calls; they are never silently mixed
into one sensor series. All source groups/roles remain available via JSON.

Configuration lexical/params/static metadata errors precede opening/forcing CSV.
After complete CSV shape/cell/clock decode, the original/default source path is
called once for the assembled frame. No partial results before a later bad row.
The complete result is identical to the corresponding JSON value request's
expected envelope, including source plot cell kinds and original index storage.

## PostgreSQL carrier

Configuration is {transportPolicyId, requestTemplate}. The template is the exact
public SQL request with all three relation arrays empty. One CSV encodes their
union with exactly these headers:

relation,equipment_id,series_id,sensor_role,unit,timestamp_utc,window_start,window_end,value,operating_status

relation is the literal history, sensor_history or sweep_series. All other cells
use the tagged cell codec. Fields absent from that relation's declared original
schema must be empty; required fields keep source nullability and type. No extra
relation/column or dynamic SQL identifier is accepted. Timestamps are original
textual timestamptz values; the actual PostgreSQL parser/session timezone governs
its native precision/range, with errors retained. No invented nanosecond promise
or shared pandas microclock is imposed. A DOUBLE sensor cell may be NaN/Inf/-0;
parameters and role limits still follow their separate source validation.

Typed PostgreSQL text cannot contain NUL; this intrinsic backend domain must be
reported as invalid_input at the owned field, not a stripped identity. The JSON
lexer still preserves escaped NUL before that type check. Pandas/plain metadata
strings retain NUL where their original path accepts it. No cross-profile NUL
identity or universal malformed-carrier equivalence is claimed.

After atomic decode, the relations are bound through the real binary numeric
transport, original helper DDL/query and complete five-column response. There
are no synthetic per-sample bands. All-null/missing-series, no-row and wrong-unit
outputs preserve the selected original query; they do not become healthy by
CSV defaulting. Default unavailable metadata refuses before this CSV is read.

## CSV qualification requirements

Each valid hand request with one frame, and every typed SQL relation request,
gets an independent CSV encoding and a hash-bound reference to its unchanged
complete JSON hand expected body. JSON-empty-batch is explicitly JSON-only,
not relabeled a header-only CSV. Mixed Boolean/text typed-SQL refusals stay
wire-only controls, not upstream science credit. Freeze CRLF/LF/quote/NUL/header/
blank/null/type/decimal/nanosecond/limit and metadata/preaccess precedence cases
before first native CSV calls. No implementation or CSV conformance is claimed
by this source contract alone.
