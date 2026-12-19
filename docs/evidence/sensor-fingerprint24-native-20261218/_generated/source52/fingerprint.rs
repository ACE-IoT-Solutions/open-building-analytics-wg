//! Original params_fingerprint: safe sorted/default-space JSON then SHA1[:12].
//! Unlinked source; the exact cached SHA1 dependency is proposed separately.
use super::{
    defaults::Rule,
    parameters::Parameters,
    wire::{fingerprint_json, NumberError},
};
use sha1::{Digest, Sha1};
use std::fmt::Write;

#[derive(Debug)]
pub(super) enum Error {
    Number(NumberError),
    Safe(super::fingerprint_safe::Error),
}

pub(super) fn parameters(rule: Rule, values: &Parameters, gates: bool) -> Result<String, Error> {
    let record = values
        .fingerprint_record(rule, gates)
        .map_err(Error::Safe)?;
    let bytes = fingerprint_json(&record).map_err(Error::Number)?;
    Ok(prefix(bytes.as_bytes()))
}

fn prefix(bytes: &[u8]) -> String {
    let digest = Sha1::digest(bytes);
    let mut text = String::with_capacity(12);
    for byte in &digest[..6] {
        write!(text, "{byte:02x}").expect("String writes cannot fail");
    }
    text
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cached_library_documented_legacy_digest_prefix() {
        // RustCrypto sha1-0.10.6 README/lib.rs independently cites full SHA1
        // 2aae6c35c94fcfb415dbe95f408b9ce91ee846ed for these literal bytes.
        assert_eq!(prefix(b"hello world"), "2aae6c35c94f");
    }
}
