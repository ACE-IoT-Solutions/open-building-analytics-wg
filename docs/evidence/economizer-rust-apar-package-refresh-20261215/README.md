# Packaged Rust refresh after APAR diagnostic append optimization

Fresh installed-artifact functional acceptance passes on exact source
0340a3e2eaad0ddc1ea578e599e9edff980dc162. This additive proof leaves all prior
b263/289f/native admission receipts immutable. No source, fixtures, capability or
versioned package manifest was edited during these producers.

The only core source paths changed from b263 are apar/diagnostics.rs and apar/engine.rs.
Review confirms destinations are resolved once, original diagnostic values are appended
by position, and the same public ordered map is materialized afterward. Mathematical
operations, input validation, prepared state and fold order are unchanged. The accompanying
frontend DOM reuse change has no packaged core/CLI source effect. This proof establishes
artifact functionality; it makes no timing claim about the interrupted browser runs.

Rust1.85.0 uses explicit RUSTC/RUSTDOC and bin PATH through the preserved cargo185.sh,
with CARGO_HOME=/tmp/oba-fc06-cargo-cache. Local caffeinate -i wrappers prevented idle
sleep during these commands without changing system settings. No servers were touched.

The freshly packaged core passes41 packaged tests,2737 external public consumer cases,
110 exact catalog descriptions, typed guards and changed/missing bundle tamper refusals.
The actual complete2737 output stream SHA256 is
 a8b38b8ba0be31b68dd811f8c77c90eb558b7e60195af2bfeee588d2e7fada5e,
byte-identical to the prior pre-optimization packaged capture. This stream includes355
exact five-field/typed-error economizer cases,454 complete-window AirCx cases and351
full-output APAR cases. Deterministically compressed raw requests and actual outputs are
committed with decompressed pins; expectations still come from the original public vectors.

The freshly packaged CLI was installed with cargo from its extracted crate and the extracted
final core path, then exercised outside the checkout against external data-only fixtures.
All2737 cases,355 economizers and110 exact descriptions pass. Offline CLI package lock
resolution occurs only in an exact-source staging copy. Both extracted core/CLI src and
core bundle bytes are independently compared against this exact source and inventoried.

Root's ordinary2737 conformance report was copied only after its corpus digest matched both
the isolated source and Root's integrated source:
e7e6aaadc4f2fdde7baa2a74b9b5cef083c09550e37112e719a94edc349aae6b.
The report SHA256 is82e606caa701e70e391da0b0c2089fbe8a151976d23254d9cbf612eb13dcc9bb.
The supplied actual optimized WASM hash is independently verified as
8ed27599f61732abdc049b7c0aa86d1474d9f5fb778e40e0406d374a61268f08.
Unrelated507 public WASM controls were not repeated; their prior proof is preserved.

Fresh core crate SHA256: dac656fce86054cc02b9d885a86af92de1cb0da24803dfcb94e164936398f558.
Fresh CLI crate SHA256: e9b84af0d786f45b12f82a4c7d282b7b1a129ee0402d64a11d92e04e8589aacc.
Installed CLI SHA256:6ce3b45f2fb300d56c838c13d63301a46c74cfe883913db3775ac00f4b3e955a.
Archives, extracted consumers and installed binary remain under
/tmp/oba-economizer-rust-apar-refresh-proof-20261215. All native producer first runs passed; original
logs are retained. No publication, tag, push, browser timing or budget acceptance occurred.

The first summary-only capture-count attempt included the leading metadata array and stopped
before compression. Its setup error is preserved; corrected counting excludes that array.
