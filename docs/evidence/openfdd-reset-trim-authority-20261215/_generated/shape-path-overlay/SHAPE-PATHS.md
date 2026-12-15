# Exact-key object shape pointers

This additive API clarification follows independent review of both frozen private
candidates. Original candidates and all hand expectations remain unchanged.

When an object has missing required keys or unexpected extra keys, a `shape`
refusal points to that containing object. The top-level request therefore uses
the empty JSON Pointer, and a malformed history row key set uses `/history/i`
with its original row index. Do not choose an arbitrary missing/extra member as
the key-set error pointer. This avoids introducing an unspecified ordering among
several absent or extra fields.

Other owned field and value errors keep their existing pointers and codes.
In particular unknown parameter and role names still point to their escaped keys;
wrong scalar types, profile/rule identity, poll, timestamp, equipment and duplicate
timestamp errors retain the documented field pointers and phase order.

This changes no scientific operation, valid request, timeline or source summary.
Both private freezes remain immutable. Apply any necessary pointer adjustment only
in a separately reviewed production overlay and preserve the original observations.
