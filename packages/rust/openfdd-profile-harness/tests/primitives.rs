use num_bigint::BigInt;
use oba_source_profile_harness::openfdd_profile::{
    clock,
    literals::{confirmation, flow, rss, Kind, Literal},
    numeric::{ratio_f64, seconds, Numeric},
};
#[test]
fn renderer_literal_kinds() {
    assert_eq!(Literal::from_f64(3.0).unwrap().kind, Kind::Integer);
    assert_eq!(Literal::from_f64(0.1).unwrap().kind, Kind::Numeric);
    assert_eq!(Literal::from_f64(-0.0).unwrap().text, "0");
    assert_eq!(Literal::from_f64(2147483648.0).unwrap().kind, Kind::Bigint);
    assert!(Literal::from_f64(f64::NAN).is_err());
}
#[test]
fn rss_binary64_bits() {
    assert_eq!(rss(0.1, 0.2, None).unwrap().to_bits(), 0x3fcc9f25c5bfedd9);
    assert_eq!(
        (0.1f64 * 0.1 + 0.2f64 * 0.2).sqrt().to_bits(),
        0x3fcc9f25c5bfedda
    );
    assert_eq!(rss(3.0, 4.0, None).unwrap(), 5.0);
    assert!(rss(50000.0, 0.1, None).is_err());
}
#[test]
fn numeric_display_scales() {
    let a = Numeric::parse("0.1").unwrap();
    let b = Numeric::parse("0.20").unwrap();
    assert_eq!(a.add(&b).unwrap().text(), "0.30");
    assert_eq!(a.mul(&b).unwrap().text(), "0.020");
    assert_eq!(Numeric::parse("-0.00").unwrap().text(), "0.00");
    assert_eq!(Numeric::parse("2e-6").unwrap().text(), "0.000002");
    assert_eq!(Numeric::parse("1e3").unwrap().text(), "1000");
}
#[test]
fn decimal_half_away_rounding() {
    for (a, b) in [("0.125", "0.13"), ("-0.125", "-0.13")] {
        assert_eq!(Numeric::parse(a).unwrap().round(2).unwrap().text(), b);
    }
    assert_eq!(
        Numeric::parse("125").unwrap().round(-1).unwrap().text(),
        "130"
    );
}
#[test]
fn division_scale_and_sqrt() {
    let h = Numeric::parse("3600.0").unwrap();
    assert_eq!(
        Numeric::parse("0.000002").unwrap().div(&h).unwrap().text(),
        "0.0000000005555555555555555556"
    );
    assert_eq!(
        Numeric::parse("0.0").unwrap().div(&h).unwrap().text(),
        "0.00000000000000000000"
    );
    assert_eq!(
        Numeric::parse("0.05").unwrap().sqrt().unwrap().text(),
        "0.22360679774997897"
    );
    assert!(Numeric::parse("-1").unwrap().sqrt().is_err());
    assert!(h.div(&Numeric::integer(0)).is_err());
}
#[test]
fn original_lexical_utc_microseconds() {
    let a = clock::parse_utc("2026-01-01T00:00:00Z").unwrap();
    let b = clock::parse_utc("2026-01-01T00:00:00.000001Z").unwrap();
    assert_eq!(a, 1767225600000000);
    assert_eq!(b, a + 1);
    assert_eq!(
        clock::parse_utc("2026-01-01T00:00:00.000001000+00:00").unwrap(),
        b
    );
    assert_eq!(clock::float_tick(1767225600.000001).unwrap(), b);
    assert!(clock::float_tick(1767225600.0 + 2f64.powi(-22)).is_err());
}
#[test]
fn lexical_refusals() {
    for s in [
        "2026-01-01T00:00:00.0000001Z",
        "2026-01-01T00:00:00.000001001Z",
        "2026-01-01T00:00:00Zjunk",
        "2026-01-01T00:00:00-0500junkZ",
        "2026-01-01T00:00:00Z+00:00",
        "2026-01-01T00:00:00Z\n",
        "2026-02-30T00:00:00Z",
        "2026-01-01T00:00:00",
        "2026-01-01T00:00:00.١٢٣٤٥٦Z",
    ] {
        assert!(clock::parse_utc(s).is_err(), "{s}");
    }
    assert_eq!(
        Numeric::parse("١.٢").unwrap_err().code,
        "invalid_numeric_text"
    );
}
#[test]
fn exact_accumulation_not_binary64_sum() {
    let threshold = Literal::from_f64(0.30000000000000004)
        .unwrap()
        .numeric()
        .unwrap();
    assert!(!threshold.reached(100000 + 200000));
    assert!(threshold.reached(300001));
    assert_eq!(
        clock::intervals(&[0, 3_600_000_000, 7_200_000_001]).unwrap(),
        vec![(3_600_000_000, false), (0, true), (0, false)]
    );
    assert!(clock::intervals(&[1, 1]).is_err());
}
#[test]
fn correctly_rounded_rational_projection() {
    let ticks = 12884901888015625;
    let expected = f64::from_bits(0x4208000000002000);
    assert_eq!(seconds(ticks).unwrap(), expected);
    assert_ne!(ticks as f64 / 1_000_000.0, expected);
    assert_eq!(clock::float_tick(expected).unwrap(), ticks);
    assert_eq!(
        clock::float_tick(2f64.powi(35)).unwrap_err().code,
        "ambiguous_timestamp"
    );
    assert_eq!(ratio_f64(BigInt::from(1), BigInt::from(10)).unwrap(), 0.1);
}
#[test]
fn wire_refusals_preserve_signed_zero() {
    assert_eq!(confirmation(600.0).unwrap().0, 10.0);
    assert!(confirmation(-0.0).unwrap().0.is_sign_negative());
    assert_eq!(confirmation(-0.0).unwrap().1.text, "0");
    assert_eq!(flow(-1.0).unwrap(), -1000.0);
    assert_eq!(
        confirmation(f64::from_bits(1)).unwrap_err().code,
        "wire_conversion_underflow"
    );
    assert_eq!(flow(f64::MAX).unwrap_err().code, "wire_conversion_overflow");
}
#[test]
fn numeric_work_bounds_are_typed() {
    for s in ["1e99999", "1e-99999"] {
        assert_eq!(Numeric::parse(s).unwrap_err().code, "numeric_profile_limit");
    }
    assert!(Numeric::parse("1e-1000").unwrap().to_f64().is_err());
    assert!(Numeric::parse("1e1000").unwrap().to_f64().is_err());
    assert!(Numeric::parse("1e2e3").is_err());
    assert!(Numeric::parse(".").is_err());
}

#[test]
fn extreme_round_scale_is_typed() {
    assert_eq!(
        Numeric::integer(1).round(i32::MIN).unwrap_err().code,
        "invalid_scale"
    );
}
