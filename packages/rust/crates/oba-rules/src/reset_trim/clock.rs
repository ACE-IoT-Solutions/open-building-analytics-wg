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
    let number = |start, end| -> Option<i64> {
        let bytes = &b[start..end];
        if !bytes.iter().all(u8::is_ascii_digit) {
            return None;
        }
        Some(bytes.iter().fold(0, |n, d| n * 10 + (d - b'0') as i64))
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
        number(20, b.len() - 1)? * 10i64.pow((6 - n) as u32)
    };
    let previous = year - 1;
    let prior_days: i64 = days[..(month - 1) as usize].iter().sum();
    let ordinal =
        365 * previous + previous / 4 - previous / 100 + previous / 400 + prior_days + day - 1;
    // Four year digits and the checks above bound this exact positive clock by
    // 315537897599999999 (9999-12-31T23:59:59.999999Z), below i64::MAX.
    Some(((((ordinal * 24 + hour) * 60 + minute) * 60 + second) * 1_000_000 + fraction) as i128)
}

#[cfg(test)]
mod tests {
    use super::*;
    // Canonical Gregorian UTC timestamps, with an exact bounded microsecond clock.
    fn original_i128(s: &str) -> Option<i128> {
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

    #[test]
    fn bounded_clock_matches_original_i128_calendar_and_lexical_validation() {
        assert_eq!(parse("0001-01-01T00:00:00Z"), Some(0));
        assert_eq!(
            parse("9999-12-31T23:59:59.999999Z"),
            Some(315537897599999999)
        );
        for year in 1..=9999 {
            for month in 1..=12 {
                for day in [1, 28, 29, 30, 31] {
                    let text = format!("{year:04}-{month:02}-{day:02}T23:59:59.123456Z");
                    assert_eq!(parse(&text), original_i128(&text), "{text}");
                }
            }
        }
        for year in [1, 4, 100, 400, 1600, 1700, 1900, 2000, 2024, 9999] {
            for month in 1..=12 {
                for day in 1..=31 {
                    for fraction in [
                        "", ".0", ".1", ".01", ".001", ".0001", ".00001", ".000001", ".999999",
                    ] {
                        let text = format!("{year:04}-{month:02}-{day:02}T00:00:00{fraction}Z");
                        assert_eq!(parse(&text), original_i128(&text), "{text}");
                    }
                }
            }
        }
        for bad in [
            "",
            "0000-01-01T00:00:00Z",
            "10000-01-01T00:00:00Z",
            "2024-00-01T00:00:00Z",
            "2024-13-01T00:00:00Z",
            "2024-01-00T00:00:00Z",
            "2024-01-01T24:00:00Z",
            "2024-01-01T00:60:00Z",
            "2024-01-01T00:00:60Z",
            "2024-01-01T00:00:00.Z",
            "2024-01-01T00:00:00.0000000Z",
            "2024-01-01T00:00:00+00:00",
            "２０２４-01-01T00:00:00Z",
            "2024-01-01T00:00:00.éZ",
            "2024-01-01t00:00:00Z",
            "2024-01-01T00:00:00z",
        ] {
            assert_eq!(parse(bad), original_i128(bad), "{bad}");
        }
    }
}
