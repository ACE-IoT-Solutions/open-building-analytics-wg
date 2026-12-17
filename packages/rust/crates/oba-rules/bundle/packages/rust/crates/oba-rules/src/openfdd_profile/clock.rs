//! Exact microsecond UTC clocks and uniquely reconstructable binary64 transport.
use super::{
    error::{Error, Result},
    numeric::{ratio_f64, seconds},
};
use num_bigint::BigInt;
use num_integer::Integer;
use num_traits::ToPrimitive;
pub const HOUR: i128 = 3_600_000_000;
fn invalid() -> Error {
    Error::new(
        "invalid_timestamp",
        "Complete explicit UTC calendar token required",
    )
}
fn number(s: &str) -> Result<i64> {
    if s.is_empty() || !s.bytes().all(|b| b.is_ascii_digit()) {
        return Err(invalid());
    }
    s.parse().map_err(|_| invalid())
}
pub fn parse_utc(token: &str) -> Result<i128> {
    if !token.is_ascii() {
        return Err(invalid());
    }
    let s = token
        .strip_suffix('Z')
        .or_else(|| token.strip_suffix("+00:00"))
        .ok_or_else(invalid)?;
    if s.len() < 19
        || &s[4..5] != "-"
        || &s[7..8] != "-"
        || &s[10..11] != "T"
        || &s[13..14] != ":"
        || &s[16..17] != ":"
    {
        return Err(invalid());
    }
    let y = number(&s[..4])?;
    let m = number(&s[5..7])?;
    let d = number(&s[8..10])?;
    let h = number(&s[11..13])?;
    let min = number(&s[14..16])?;
    let sec = number(&s[17..19])?;
    let leap = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
    let days = [
        31,
        if leap { 29 } else { 28 },
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ];
    if !(1..=9999).contains(&y)
        || !(1..=12).contains(&m)
        || d < 1
        || d > days[(m - 1) as usize]
        || h > 23
        || min > 59
        || sec > 59
    {
        return Err(invalid());
    }
    let fraction = if s.len() == 19 {
        ""
    } else {
        s[19..]
            .strip_prefix('.')
            .filter(|v| !v.is_empty())
            .ok_or_else(invalid)?
    };
    if !fraction.bytes().all(|b| b.is_ascii_digit()) {
        return Err(invalid());
    }
    if fraction.bytes().skip(6).any(|b| b != b'0') {
        return Err(Error::new(
            "timestamp_precision",
            "Submicrosecond evidence cannot be truncated",
        ));
    }
    let mut micros = String::from(&fraction[..fraction.len().min(6)]);
    while micros.len() < 6 {
        micros.push('0');
    }
    let yy = y - i64::from(m <= 2);
    let era = yy.div_euclid(400);
    let yoe = yy - era * 400;
    let mp = m + if m > 2 { -3 } else { 9 };
    let doy = (153 * mp + 2) / 5 + d - 1;
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    let epoch_days = era * 146097 + doe - 719468;
    Ok(
        (epoch_days as i128 * 86400 + h as i128 * 3600 + min as i128 * 60 + sec as i128)
            * 1_000_000
            + number(&micros)? as i128,
    )
}
pub fn float_tick(value: f64) -> Result<i128> {
    if !value.is_finite() {
        return Err(invalid());
    }
    let bits = value.to_bits();
    let exponent = ((bits >> 52) & 2047) as i32;
    let mantissa = bits & ((1u64 << 52) - 1);
    let sig = if exponent == 0 {
        mantissa
    } else {
        mantissa | (1u64 << 52)
    };
    let power = if exponent == 0 {
        -1074
    } else {
        exponent - 1023 - 52
    };
    let mut n: BigInt = BigInt::from(sig) * 1_000_000u32;
    let d = if power >= 0 {
        n <<= power as usize;
        BigInt::from(1)
    } else {
        BigInt::from(1) << (-power) as usize
    };
    let (mut q, r) = n.div_rem(&d);
    if &r * 2 > d || &r * 2 == d && q.is_odd() {
        q += 1;
    }
    if bits >> 63 != 0 {
        q = -q;
    }
    let tick = q
        .to_i128()
        .ok_or_else(|| Error::new("timestamp_precision", "Clock exceeds exact tick transport"))?;
    if seconds(tick)? != value {
        return Err(Error::new(
            "timestamp_precision",
            "Coordinate does not reconstruct exact microsecond",
        ));
    }
    if seconds(tick - 1)? == value || seconds(tick + 1)? == value {
        return Err(Error::new(
            "ambiguous_timestamp",
            "Adjacent ticks share binary64 coordinate",
        ));
    }
    let minimum = parse_utc("0001-01-01T00:00:00Z")?;
    let maximum = parse_utc("9999-12-31T23:59:59.999999Z")?;
    if tick < minimum || tick > maximum {
        return Err(invalid());
    }
    Ok(tick)
}
pub fn intervals(ticks: &[i128]) -> Result<Vec<(i128, bool)>> {
    let mut result = Vec::with_capacity(ticks.len());
    for (i, pair) in ticks.windows(2).enumerate() {
        let d = pair[1] - pair[0];
        if d <= 0 {
            return Err(invalid().at(format!("/rows/{}", i + 1)));
        }
        result.push(if d > HOUR { (0, true) } else { (d, false) });
    }
    if !ticks.is_empty() {
        result.push((0, false));
    }
    Ok(result)
}
pub fn exact_ratio(n: i128, d: i128) -> Result<f64> {
    ratio_f64(BigInt::from(n), BigInt::from(d))
}
