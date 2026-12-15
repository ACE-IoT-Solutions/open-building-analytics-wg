//! Canonical Gregorian UTC timestamps, with an exact bounded microsecond clock.
pub fn parse(s: &str) -> Option<i128> {
    let b = s.as_bytes();
    if !(20..=27).contains(&b.len())
        || b[4] != b'-'
        || b[7] != b'-'
        || b[10] != b'T'
        || b[13] != b':'
        || b[16] != b':'
        || *b.last()? != b'Z'
    {
        return None;
    }
    let number = |start, end| -> Option<i128> {
        let bytes = &b[start..end];
        if !bytes.iter().all(u8::is_ascii_digit) {
            return None;
        }
        Some(bytes.iter().fold(0, |n, d| n * 10 + (d - b'0') as i128))
    };
    let year = number(0, 4)?;
    let month = number(5, 7)?;
    let day = number(8, 10)?;
    let hour = number(11, 13)?;
    let minute = number(14, 16)?;
    let second = number(17, 19)?;
    if year == 0 || !(1..=12).contains(&month) || hour > 23 || minute > 59 || second > 59 {
        return None;
    }
    let leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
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
    if day < 1 || day > days[(month - 1) as usize] {
        return None;
    }
    let fraction = if b.len() == 20 {
        0
    } else {
        if b[19] != b'.' || b.len() < 22 {
            return None;
        }
        let n = b.len() - 21;
        number(20, b.len() - 1)? * 10i128.pow((6 - n) as u32)
    };
    let previous = year - 1;
    let prior_days: i128 = days[..(month - 1) as usize].iter().sum();
    let ordinal =
        365 * previous + previous / 4 - previous / 100 + previous / 400 + prior_days + day - 1;
    Some((((ordinal * 24 + hour) * 60 + minute) * 60 + second) * 1_000_000 + fraction)
}
