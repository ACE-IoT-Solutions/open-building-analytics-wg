# Nonblank commissioned text clarification

Before candidate freeze, the following completes the source-only semantic text checks.
No history, numerical outcome, branch or arithmetic change is supplied.

For BOTH available reheat temperaturePair kinds, description must be a string
with nonblank content (the same whitespace-only rejection used for hardwareId).
Thus a whitespace-only own-path description is invalid_binding at
/vpaccBinding/temperaturePair/description, before servingAhuId and extras.
Description and identities are never trimmed/coerced in the stored configuration.

The required calibration.provenance fields kind, trainingInterval and estimator
likewise require nonblank strings in their already specified order. A missing,
wrong-type, empty or whitespace-only value is invalid_calibration at its owned
/vpaccBinding/calibration/provenance/<field> pointer. Unknown keys retain the
already specified ordering. No other statistical configuration defaults exist.

This does NOT change own-reheat-path servingAhuId: it is required present but
may be null or ANY string including empty/whitespace, because it is not used as
an approximation identity. Approximation servingAhuId remains nonblank as pinned
in the separate admission clarification. All three source clarifications and the
original18-file packet remain authoritative together; no source packet is rewritten.

Original packet SHA256:
783a94a40585c59304947e36b76fb2ecdf51d37ae4b84a2c69c118263378962e.
