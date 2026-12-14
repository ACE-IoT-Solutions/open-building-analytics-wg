# Portable ASCII decimal CSV transport

The original Python, SQL and Axon CSV adapters passed mixed text cells directly
to Python float(). That accepts underscore separators and Unicode numerals that
the Rust and browser decimal adapters reject. The root agent wrote the preserved
four-row hand input, expected output and basis before transport evaluation.

Actual original adapters parsed temperature cells as [10, 1000, 1.2, 12]. After
the correction, all three parse [10, null, null, 12]. The known numeric neighbors
remain unchanged. The original expected stage series is true/null/null/true,
with 180 s active and 60 s covered/fault time; the final row holds no interval.

The change adds an explicit ASCII decimal grammar before mixed/text conversion,
retains the pandas round_trip numeric path, and normalizes uniformly Boolean or
nonfinite inferred columns to missing. SQL's independent, classifier, stage and
legacy M1 loaders share the same CSV number boundary. Axon's main grid and
utility CSV adapters share their number parser; its utility timestamp fraction
also rejects Unicode digits instead of allowing Python int() inference.

Outer trimming behavior is retained. This bounded change does not standardize
every language's Unicode whitespace policy. Typed numerical APIs remain strict;
CSV conversion does not authorize coercing typed strings or Booleans.

No rule predicate, temporal operator, parameter, card or canonical golden-vector
byte changed. The new conformance fixture preserves the root-authored input and
expected JSON byte-for-byte. Its original basis is kept here under the project's
documentation convention. Existing Axon integration changes are inherited and
excluded from this narrow transport handoff.

Actual focused checks: 97 pass, including the hand result in native Python and
both DuckDB/PostgreSQL primitive stage evaluators, Axon grid/utility transport,
legacy SQL loading, ASCII lexical rejection, exact f64 neighbor bits and existing
Axon transport contracts. Ruff checks/format and Pyrefly pass; the existing pandas
stub annotation remains. These are not 97 new catalog vectors or a new numerical
oracle. No compiled Haxall rule rerun is claimed in this isolated fix.

R already uses an anchored [0-9] decimal grammar. An actual unchanged R 4.6.2
parser probe also gives [10, null, null, 12]; only the owned probe container was
created and removed. No R package source changed, and no new previous-runtime
or full-package check is inferred from that small probe.

The specification wording changes the shared report digest. Root will admit this
as a separate transport-fix batch after Axon publication and refresh affected
native reports and R checks against the final integrated source. This isolated
handoff does not overwrite those canonical reports or claim remote CI acceptance.

Root admission independently passes97 focused checks in2.89s. A clean project
environment exposed a test-only repository-namespace import omission; the new
test now uses the existing ROOT bootstrap convention, without parser/math or
oracle changes. Specification wording explicitly requires finite binary64
conversion results; finite underflow to zero remains valid. Both original
handoff evidence and this narrow correction remain recorded.

The complete root gate passes3,720 pytest cases with one historical skip,
51 Rust tests and all77 mutation controls. Native Axon passes1,005 cases and
complete Python parity. Both pinned R runtimes pass1,005 cases, utilities,
namespace/CLI guards and clean package checks; their installed source manifests
remain byte-exact to the maintained original. A [fresh installed wheel](installed-wheel.json),
built from sdist and tested outside the checkout, passes all1,005 cases through
each of two loaders with full-output parity,16 exact descriptions/bundled cards,
five typed-input fixtures and the new ASCII/mixed-neighbor controls. Report
refresh, final CI and actual publication remain separate gates.

All six final native reports are now fresh with1,005 cases each and80 verified
cells. Catalog generation/check and seven freshness tests pass. The [root
receipt](root-integration.json) pins both the initial test-import failure and
corrected pass, global/native logs and exact corpus digests. Original canonical
rules/classifiers/vectors remain unchanged. No extra full local browser suite
is claimed; final CI validates the refreshed metadata.

After rebasing onto retargeted C2 d355ada, all five maintained parser files
remain unchanged. Catalog generation/check and seven tests pass again in1.20s;
only generated source provenance refreshes. Axon public acceptance at027dc699
now succeeds independently; [receipt](../axon/live-acceptance.md). This staged
transport change has no separate full local browser rerun; final CI remains
required before merge.
