# Recovering compiled names for saved SZVAV profiles

The retained original Rust WASM still contained function names before binding and
optimization. One separate reconstruction used the existing wasm-bindgen 0.2.130
and wasm-opt 130 with the original optimization setting and retained debug names.
No Rust compilation, evaluation, browser launch or profiling run occurred.

Every complete noncustom section record, its sequence and the header match the
original shipping WASM byte for byte, including code, data, imports and exports.
There are 1,282 functions, including 59 imports, with 1,281 recovered names. All
899 indexed frames in the nine original CPU profiles have byte offsets inside the
matching original function bodies. Root independently checked the section bytes
and these offsets; the names therefore identify the same compiled bodies at the
original indices. The reconstructed artifact was never substituted for shipping.

The [compiled-function review](compiled-function-review.md) retains the limits.
Observed stacks include role lookup, dynamic JSON indexing and byte comparison.
They support investigating request-local column access. Other byte-comparison
samples remain unassigned, and inlined functions do not isolate admission from
folding. These are whole-profile sample counts, not per-request CPU time or an
estimate of the improvement any change will produce. No optimization, new timing
acceptance or restoration of missing cold coverage follows from naming functions.

The shipping WASM SHA256 remains
`a90a8b62754e34180a1e42d7625a914251ea0e8872ea2ef3237936cf3a2494ce`.
The named reconstruction has SHA256
`fbe01827a235009a33bfea439b0a6eb0900dcc4d020812bf322681349e93e24b`.
The [separate immutable proof archive](_generated/original-proof.tar.gz) is
8,929,890 bytes with 49 safe unique members and SHA256
`413304d36a5da5a566e179b94cd05b10d029002dd81fa885cb17baabd1e6bddb`.
It preserves the original raw/shipping inputs, named output, actual tools and
defaults witnesses, transformation driver/logs, index map, original profiles and
saved-only resolution. Root reread all 36,180,924 member bytes and verified the
exact hash/size/member set. The independent [binary](root-binary-review.json),
[profile](root-profile-review.json) and [archive](root-archive-review.json) reviews
state their scopes.

The [original diagnostic failure](../szvav-a90-diagnostic135-20261216/README.md)
and all earlier failed acceptance campaigns remain unchanged. This is diagnostic
evidence for educational reference screening logic, not commissioned controls or
a deployed performance claim.
