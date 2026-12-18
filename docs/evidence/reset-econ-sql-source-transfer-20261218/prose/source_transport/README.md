# Owned lexical transport draft

The Number token is an owned record, never a string subclass. Literal numeric spellings cannot
pass exact string identity or column-name guards. Only requested fields convert to binary64;
unreferenced huge numerical tokens are not eagerly converted. Decoded duplicates retain the
stdlib decoder's last-value semantics. All shape/priority validation remains family-owned.

This module does not settle the unresolved lone-surrogate/Unicode whitespace questions. Its
stdlib decoder can retain lone escaped surrogates in strings; no downstream label mapping is
wired yet. A later reviewed family lexical policy must explicitly decide this before execution.
No VPACC depth127/scalar policy or schedule PG-TEXT guard is borrowed by default.

Raw UTF-8 bytes decode strictly; text input is an exact unclassed str. Typed callers may not
smuggle Number or subclass labels into the lexical-owned path. No recursive input coercions.
This is newly authored source, not a claim of arbitrary original-adapter JSON parity.
