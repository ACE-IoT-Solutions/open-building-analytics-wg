# Ordinary JSON kind boundary correction

The raw VPACC request decoder and economizer CLI/WASM decoders used serde_json's
arbitrary-precision `Value` deserializer for caller objects. Its private Number
map convention incorrectly promoted an ordinary JSON object into a number.
For example, `coverageFloor: {"$serde_json::private::Number":"0.5"}` reached
missing-binding refusal instead of the source-owned parameter refusal. The
independent original two VPACC controls and first Python/WASM results are copied
unchanged here. The additional economizer control was written and hashed before
its first actual WASM/CLI queries: an object-valued `econ1_damper_max` produced
`invalid_binding` instead of `invalid_parameter /params/econ1_damper_max` on
run_economizer, preflight_economizer, retained batch parameters and the CLI.

The new local transport helper borrows RawValue tokens and directly projects
objects/arrays through explicit container visitors. Only scalar lexemes enter
Value deserialization. This keeps ordinary objects, escaped keys and strings,
last duplicate values, lexical map order, exact arbitrary-precision numbers,
binary64 conversion, signed zero and the existing recursion budget. The helper
returns owned Values. It does not change global map mode, discard fields, rename
keys or alter source admission/evaluation code. Availability still precedes
request decoding; parameter validation still owns its original phase and pointer.
The typed Value APIs and all scientific/admission modules are unchanged.

Validation used Rust 1.85.0 with explicit rustc/rustdoc, offline Cargo, pinned
wasm-pack 0.15.1 and actual admitted 110-card metadata. All 166 workspace tests
passed, including seven new transport tests. Scoped clippy passed with only the
two previously established lint classes allowed (precedence/nonminimal_bool).
The external source-pinned conformance report passes 2810/2810. Copies of the
original independent API runners pass all 48 primary and 183 metadata controls;
the 20 wire requests run through the real CLI, while host NumPy/pd.NA controls
remain Python-only. No blind candidate or original fixture was edited.

Actual compiled WASM preserves complete output bytes for all original 85 VPACC
histories and all 355 economizer cases through direct and retained APIs. The 96
existing economizer parameter/priority guards pass. Ten further preauthored raw
WASM edge controls cover escaped private keys, mixed keys, duplicate containers,
newline keys, huge and tiny numbers and signed zero. Availability probes observe
zero caller Proxy property reads. Fresh valid parameters recover after the
object-valued refusal. Exports include run_vpacc, run_economizer,
preflight_economizer and economizerbatch_new/run.

Fresh core and CLI crate archives were extracted and every payload file compared
to both source and archive. The extracted CLI was actually installed against the
extracted core, offline with the same Rust version. Its 85 VPACC and 355 economizer
requests preserve exact exit status/stdout/stderr bytes, and its new economizer
object control now returns the owned parameter refusal. Archive hashes, installed
binary hash and complete external output hashes are in the receipts. The install
uses a debug build and the existing local target directory to conserve disk.

The built portal passes all 15 selected VPACC/economizer functional browser tests.
After Root coordinated an idle host, the first unmodified performance cohort
passes all five original tests under scoped caffeinate with one worker: all nine
2000-row native worker cohorts remain below 5ms and all three chart cohorts remain
below 16.7ms. Raw first samples are retained under `_generated`; no budgets,
warmups, samples, endpoints, caches or cohorts were changed.

Original failures are preserved: the first new test compile used the wrong typed
error access; a test expectation then incorrectly assumed `1e+999` serialization
instead of pinned `1e999`; shared host ENOSPC interrupted the first install and
portal build; and the first functional invocation used repository cwd where one
existing test requires web cwd. Corrected invocations pass. There was no timing
retry. Generated portal content and the temporary browser configuration are not
part of this correction. Root owns the later complete hosted browser run and
final artifact/publication decision; no remote mutation was performed here.

These are educational reference screening rules, not commissioned controls.
Passing tests and pinned replay provide bounded regression evidence.
