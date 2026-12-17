//! External SDK probe: forward untouched bytes and preserve the complete public envelope.
use std::io::{self, Read};
fn main() {
    let mut args = std::env::args().skip(1);
    let family = args.next().expect("aggregate family");
    let rule = args.next().expect("explicit rule");
    assert!(args.next().is_none());
    let mut raw = Vec::new();
    io::stdin().read_to_end(&mut raw).unwrap();
    let body = match family.as_str() {
        "oa1" => oba_rules::minimum_oa::evaluate_raw(&rule, &raw)
            .unwrap_or_else(|error| error.envelope()),
        "chw1" => oba_rules::chilled_water::evaluate_raw(&rule, &raw)
            .unwrap_or_else(|error| error.envelope()),
        _ => panic!("unknown aggregate family"),
    };
    println!("{}", serde_json::to_string(&body).unwrap());
}
