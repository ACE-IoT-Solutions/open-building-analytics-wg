# Isolated CDL admission and ASCII ingress guards

This candidate is `/tmp/oba-cdl-admission-guards-20261214`, copied from the frozen CDL4
candidate `f783402e107ee95367363e2cb14061d68d95148e3b53a6ece291fe0f6cf4b123`.
It changes Python transport/report administration and tests. Rust fault math, generator math,
hand-built graphs, Modelica sources, cards and canonical expected arrays remain unchanged.
No shared file, capability declaration, canonical report or remote deployment was changed.

Before implementation, Root independently recorded duplicate-card, duplicate-case and extra
selected-runtime failures in `root-hand/`. The twelve additional metadata controls failed on
the original code before fixes. The copied altered CLI control was also authored before fixes;
it was first executed after the fix and rejects before Cargo. The original test source and
hashes are archived. Later additions exercise binary custody and promotion compatibility;
they are not relabeled as preimplementation controls. No numerical fault oracle was generated.

`admission.py` rejects duplicate catalog IDs and duplicate case IDs per selected rule. Returned
native rows must match requested rule/case identities exactly once. Pass flags, difference
lists, unsupported rows, process exit and native counters must agree. Truthful failed and
unsupported evidence remains present and red; these checks do not turn it into missing rows.

`provenance.py` compares the selected and executing package file sets symmetrically, including
extra selected Python/JSON files. It checks helper/schema identity, import-time source identity,
actual entry-point bytes and the complete corpus before collection and after execution. Those
checks repeat immediately before writing evidence. A byte-identical external entry point is
allowed; an altered copy importing the real package rejects. Stale output is removed before
validation, and successful JSON replacement is atomic. Generated/cache directories stay outside
the maintained source set. These changes are CDL-local; foreign-language helpers are unchanged.

`execution.py` invokes locked Cargo with explicit `--bin oba-cdl` and compiler-artifact JSON.
It selects the artifact whose source is this package's main entry point. Only that produced
binary is used for ordinary execution. Its bytes are copied and checked into the per-run
artifact directory, then executed and checked again before evidence publication. Keeping the
copy prevents later ordinary Cargo rebuilds from replacing the executable named by old receipts.
The identity sidecar retains producer/archive paths, binary SHA, source hashes, lock hash and
build command. Runtime-version strings bind the binary SHA without changing the result schema.
Debug binaries remain run-only and cannot become canonical evidence through the legacy wrapper.
This is local consistency under a trusted Cargo/PATH environment, not hostile-tool attestation.

Candidate flags retain their existing noncanonical engine names. The handwritten candidate
stays scoped to its three explicit builders even after broader capabilities are promoted.
The absence contract uses a temporary not-implemented card rather than assuming every current
catalog card is absent. Canonical claimed-but-unknown capabilities still execute and fail;
they are not silently filtered. Complete case-set checks read canonical identities directly.

ASCII ingress is a separate control group in `test_ascii_ingress.py`. Root's original CSV,
expected values, Unicode clock witness and pre-fix observations are copied byte-exact. Seven
controls failed before this ingress fix. Typed finite conversion now rejects text and Boolean
values; CSV conversion uses a separate ASCII numeric grammar. Invalid underscore/Unicode
lexemes become missing evidence. The UTC grammar uses ASCII digits, so Unicode fractions reject
with invalid_timestamp. Every one of the 1,005 canonical CSVs, totaling 4,103 rows, produces
exactly the same parsed frames as frozen f783. This is transport identity evidence, not a new
1,005-case numerical execution claim.

The manifest records actual regression/quality counts and selected native sample receipts.
Preserved historical CDL2 execution evidence and CDL4's open stylesheet/final-constraint
roundtrip gaps remain separate. Root will independently run the full generated corpus when
admitting metadata and CI. This isolated candidate does not promote a language or close the
remaining lesson, glossary, quiz, Modelica numeric-execution or owner-decision work.
