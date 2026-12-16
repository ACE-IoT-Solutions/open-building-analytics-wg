//! Exact calendar admission and integer microsecond grid validation.
pub fn timestamp(raw: &str) -> Option<i64> {
    let b = raw.as_bytes();
    if b.len() < 20
        || b.get(4) != Some(&b'-')
        || b.get(7) != Some(&b'-')
        || b.get(10) != Some(&b'T')
        || b.get(13) != Some(&b':')
        || b.get(16) != Some(&b':')
        || b.last() != Some(&b'Z')
    {
        return None;
    }
    let field = |a: usize, z: usize| -> Option<i64> {
        let slice = b.get(a..z)?;
        if !slice.iter().all(u8::is_ascii_digit) {
            return None;
        }
        slice
            .iter()
            .try_fold(0i64, |v, c| Some(v * 10 + i64::from(c - b'0')))
    };
    let y = field(0, 4)?;
    let m = field(5, 7)?;
    let d = field(8, 10)?;
    let h = field(11, 13)?;
    let minute = field(14, 16)?;
    let s = field(17, 19)?;
    if y == 0 || !(1..=12).contains(&m) || h > 23 || minute > 59 || s > 59 {
        return None;
    }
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
    if d < 1 || d > days[(m - 1) as usize] {
        return None;
    }
    let fraction = if b.len() == 20 {
        0
    } else {
        if b.get(19) != Some(&b'.') || !(22..=27).contains(&b.len()) {
            return None;
        }
        let count = b.len() - 21;
        field(20, b.len() - 1)? * 10i64.pow((6 - count) as u32)
    };
    let prior = y - 1;
    let days_before_year = 365 * prior + prior / 4 - prior / 100 + prior / 400;
    let days_before_month: i64 = days[..(m - 1) as usize].iter().sum();
    Some(
        ((days_before_year + days_before_month + d - 1 - 719162) * 86400
            + h * 3600
            + minute * 60
            + s)
            * 1_000_000
            + fraction,
    )
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn calendar_and_fraction_are_exact() {
        assert_eq!(timestamp("1970-01-01T00:00:00Z"), Some(0));
        assert_eq!(timestamp("1970-01-01T00:00:00.000001Z"), Some(1));
        assert!(timestamp("1900-02-29T00:00:00Z").is_none());
        assert!(timestamp("2000-02-29T00:00:00Z").is_some());
        assert!(timestamp("9999-12-31T23:59:59.999999Z").is_some());
    }
}
