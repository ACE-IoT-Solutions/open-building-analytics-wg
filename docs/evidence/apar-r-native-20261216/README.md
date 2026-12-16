# Native R APAR28 source checkpoint

This isolated candidate starts at integration a5034808bc1195286dd89c56cf16cca4d10c4a00.
It is source-only: no R parse, evaluation, package build, install, lint, numerical
test, conformance or timing has run. Public R APAR capability remains unavailable;
scientific cards, original controls and expected bytes remain unchanged.

The handwritten R modules implement the separate APAR contract, qualified
context/binding,28 comparisons, role-local banks, concurrent clocks, Rule28 and
five-field output. No other-language numerical kernel was copied or translated.
The approved explicit oba_run_apar API and optional generic apar_binding adapter
are in source; other family preprocessing is preserved. Roxygen generation of
NAMESPACE/man pages remains pending source review and authorization to run tooling.

Before the first R source edit, authority-before.json pinned1,347 original
specification/card/input/control/evidence files. r-source-before.json pins the
starting R package. Exact original351 Python and Rust full five-field captures
are preserved under _generated; their comparison is regression evidence, separate
from the original independent hand controls. The source control drivers consume
the original witnesses without producing new expected scientific outputs.

Root's early source review found params opened before availability and an unsafe
JSON container/kind decoder. Original draft bytes are preserved under
_generated/first-source-transport. Hand-declared transport guard records precede
the replacement reader; their SHA is bad02f0556e446f7e895db3e5c767ff25a24d4e5d7f5a8dddf1b710b62b9d942.
The reader now preserves raw object/array/number/logical/text/null kinds and -0;
only delimited string decoding uses jsonlite. APAR availability/streaming precedes
opening params/binding/input. These are reviewed source corrections, not passing
runtime tests. One patch-format rejection made no edits and was corrected.

Reading the original clock overlay confirmed a structural homogeneous-domain
guard. Its hand controls precede that source correction (SHA
ab9196cead298cfb2a711d5604959ab3c77783449106033df2a601efe4042280).
The adapter refuses earliest coordinate-family changes; UTC text retains original
fraction/order/minute-link checks and signed projection. Raw numerical timestamps
keep their distinct binary64 domain. No implicit POSIXct conversion is admitted.

The original supplementary temporal controls also require comparisons to wait for
assessment gates while independent means warm. The fold source follows those
literals; no candidate output established this behavior. All fixes precede first
evaluation, and all original expected/control files stay frozen.

Next review must cover the complete runtime, adapters and control drivers before
any numerical execution. Initial candidate proofs do not establish installed or
public availability. Current/previous installed R,351 independent goldens, exact
five-field regression, every listed hand-control group, raw JSON/error priority,
signed-zero wire fidelity and provenance still require actual execution after
approval and quiet-lease release. No source, field-validation or latency claim
follows from this checkpoint.

After the diagnostic quiet lease, a small source-only follow-up preserves staged
compatibility: unavailable APAR conditions retain oba_not_implemented inheritance,
and oba_rules includes APAR only after card admission. The frame adapter reads
data.table columns directly without join/coercion or caller mutation. JSON file
reading preserves all bytes and refuses NUL/invalid UTF-8; three additional
hand-declared byte controls precede that correction. These changes remain
unexecuted. The original f6ce2ab8 source checkpoint stays preserved in Git; the
follow-up custody record identifies superseding file hashes.
