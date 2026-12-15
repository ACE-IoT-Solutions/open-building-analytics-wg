# Public metadata59 acceptance

These are raw probes of deployed `b3ce0a19dd860712fd99c2a1c82a0b2131bbe12f`,
not the later native APAR integration. The first browser run had nine passing checks
and eight project-prefix routing failures in the adapter. The five-line route-only
correction preserved assertions and fixtures; all seventeen browser checks then passed.
The independent canonical probe passed 1,005 cases and sixteen CDL code-copy and
original-vector downloads. The Source browser probe passed all 413 source witnesses.
Catalog provenance and conformance assets stayed byte-identical across the corrected run.

The original adapter and failure outputs are retained under `_generated/first-run`; corrected
raw outputs, before/after assets and the pinned receipt are under `_generated/corrected`.
Absolute temporary paths in raw receipts record the actual invocation environment.
These historical APAR checks assert metadata-only support; they do not claim native
APAR execution or publication of C5/C7.
