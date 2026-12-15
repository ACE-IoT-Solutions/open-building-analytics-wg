# Native frame and serving-AHU admission clarification

Adopted before either private candidate freezes, to close source-only API ambiguity.
No histories, expected numerical outcomes or algorithm changes are supplied.
The original packet and fixed-ID clarification remain unchanged.

For a structurally available channel, after the previously owned binding and
calibration phases, first require enough frame shape to enumerate headers:

- Nonobject wire frame: invalid_configuration at /frame.
- Missing columns key: missing_column at /frame/columns.
- Present nonobject columns container: invalid_configuration at /frame/columns.
- Object columns missing a required canonical role: missing_column at
  /frame/columns/<escaped canonical column>, in registry role order.
- Then check presence of timestamps and equipment_ids, in that order; a missing
  key is missing_column at /frame/timestamps or /frame/equipment_ids.
- Continue the already adopted array/length/identity/clock checks. A present
  container of the wrong type is invalid_configuration at its owned pointer.

These are wire frame conventions; a native Python DataFrame supplies its original
index and required equipment_id column under the existing separate contract.
Structural-unavailable calls still return before any frame/header access.

For available reheat, temperaturePair remains a fully declared object checked in
order: object, kind, description, servingAhuId, then extras. servingAhuId must be
PRESENT for either pair kind. For own-reheat-path its value may be null or any
string, including an empty string; this unused parent label supplies no fallback
or physical qualification. Other types refuse invalid_binding at
/vpaccBinding/temperaturePair/servingAhuId. For
qualified-serving-AHU-approximation it MUST be a nonblank string (tested for
nonblank content but never trimmed/coerced for identity), with the already
required nonblank description of the specifically serving thermal path. A null,
blank or wrong-type approximation ID refuses invalid_binding at that same pointer.
No additional identity inference, nearest-AHU lookup or default is introduced.

Original packet SHA256:
783a94a40585c59304947e36b76fb2ecdf51d37ae4b84a2c69c118263378962e.
Pin this source-only clarification alongside the original packet and identity overlay.
