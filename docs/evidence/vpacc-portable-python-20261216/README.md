# Python VPACC portable lexical boundaries

Source d0c9ed24 adds the explicit portable transport amendment and Python's lexical
guard. It preserves escaped NUL, paired Unicode escapes, decoded duplicate keys,
number lexemes and owned admission phases. It rejects lone surrogates everywhere,
non-UTF-8 bytes/BOM and paths beyond 127 containers. Nonblank metadata now uses
the explicitly adopted Unicode 25-point White_Space property, preserving identity.

The independent source review is CLEAR for all five implementation/contract/test
postimages. The additional README change only links the new contract. The policy
review distinguishes explicit OBA resource limits from JSON grammar and preserves
route gate priorities and lazy typed APIs. Neither reviewer executed evaluators.

Actual Python quality: Ruff/format and full Pyrefly passed. The first entire VPACC
native/metadata suite had 713 passes and one test-authoring failure: NumberToken
does not define value equality. The corrected test asserts actual kind and exact
lexeme; all 68 literal controls then passed. The unchanged 646 existing tests
passed in the first run. Both first failure and corrected output are preserved.
No production repair followed that failure. The actual family conformance runner
then passed all 73 VPACC cases with full diagnostics.

These are family-scoped checks and source/transport evidence, not an all-family
report refresh, installed package proof or R admission. Global reports become
stale when the shared specification changes and must be regenerated after the
combined source settles. R's owned codec implementation, comma-locale proof and
installed conformance remain separate. No R capability or scientific expectation
changed in this batch. The portable archive preserves raw logs/JUnit/diagnostics,
both source reviews, the pre-probe controls and Unicode witness metadata.
