# First R17 metadata guard executions

At ab356 source, the nine new R17 capability/projection tests passed. Twenty-two
other existing AIRCx schema tests and six distinct content tests passed. These
are Python metadata/source-custody checks; no native R scientific evaluation,
package build or installation occurred.

The original combined attempt then failed because this sparse checkout omitted
a readonly historical schema fixture. Exact HEAD Git bytes restored that fixture.
The first source-aware historical test found a real stale shared helper pin:
it expected CHW's old NIM card instead of the reviewed qualified postimage.
That failure is retained. The corresponding role/source historical test was
withheld because it relies on the same helper, not silently called passing.

Other readonly content dependencies omitted by the sparse checkout were restored
from exact Git blobs: linked implementation source, authority files, classifiers,
lesson baselines and contracts. Every setup-first failure and restoration ledger
is preserved. Passing source scopes were not broadly repeated. The all-C6 content
builder preserves complete literal teaching assets; it does not evaluate kernels.

The schedule peer separately repaired the shared helper with exact three
qualified/NIM postimage checks and transitive custody, then executed its first
corrected five controls plus the two historical tests: seven passed at a4184386.
Its exact raw log is copied with explicit peer execution attribution. Our original
failed invocation remains distinct. Root's two join-only formatter corrections
were merged unchanged at1ed10cdf; no passing nine-test replay followed them.

See _generated/metadata-first for all actual stdout/stderr, source/runtime identity,
restored-file hashes and separate peer scope. Cards and canonical schema remain
NIM/unapplied at this checkpoint; this is not R17 package qualification.
