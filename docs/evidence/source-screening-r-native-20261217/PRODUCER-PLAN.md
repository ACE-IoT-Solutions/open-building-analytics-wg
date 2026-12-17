# R screening producer closure

This is implementation coordination for the existing R3 and conformance workplans,
not a reduced completion target. Root owns the producer and existing public API;
the transport author owns new screening-wire modules in a retained checkout.

## Actual membership

The [membership inventory](_generated/canonical-source-membership.json) hashes all
159 canonical cases and their expected bodies. They are an exact subset of the
183 original source witnesses already exercised through the installed public APIs.
Every canonical expected body equals its source expected body semantically.

The other 24 source witnesses remain mandatory supplementary qualification: omitted
confirmation defaults, false-row streak resets, one null-command case and eager
versus masked overflow, including four source refusals. They are not current
canonical native-vectors. Adding them to the shared matrix would also require a
reviewed expected-error contract and producer changes in Python and Rust; a count
must not imply that these changes already happened.

With existing membership unchanged, the eventual normal R producer has 85 rules
and 2455 rows: existing 79/2296 plus 6/159. Separate transport/public qualification
must retain all 183 source witnesses and new independently frozen transport controls.

## Implementation and verification

1. Finish the native raw JSON/CSV bridge without forcing Unicode/NUL identities or
   headers through ordinary R strings. Preserve parameter and binding validation
   before input decoding or CSV file access; keep the existing fold unchanged.
2. Load canonical case, parameters, explicit binding and actual CSV bytes from each
   selected rule directory. Merge its explicit pollSeconds. Call the installed
   public native API, rather than a candidate helper or cached evaluation.
3. Compare exactly five result fields, nested key sets, scalar types, binary64 bits
   and source decimal strings. The comparison helper's saved replay covers 549
   prior public outputs and 13 mutation refusals; that is comparison evidence,
   not a fresh scientific or producer run.
4. Include all seven screening resource bytes in both R and shared digest
   collectors. Refresh affected reports by actual execution; do not restamp them.
5. Qualify the physical installed producer with current source provenance, exact
   ordered case membership, report schema and digest. Independently retain the
   supplementary source refusals and full public transport results. Only then
   review schema/card capability admission and regenerate the global matrix.

The completed normal 79 run belongs to source 8c32dfd5. New producer/helper files
change the source epoch; that old report is preserved as dated regression evidence.
