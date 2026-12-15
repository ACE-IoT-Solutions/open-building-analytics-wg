use crate::aircx::native::Result;
use chrono::{DateTime, Datelike, NaiveDate, Timelike, Utc};
use serde_json::Value;
use tz::TimeZone;
#[derive(Clone)]
pub struct Clock {
    pub tick: i64,
    pub date: String,
    pub midnight: i64,
    pub end: i64,
    pub minute: u32,
    pub weekday: u32,
    pub hour: i64,
    pub hour_label: String,
}
fn error(code: &'static str, path: &str) -> crate::aircx::native::Failure {
    (code, path.to_owned())
}
pub fn date(s: &str) -> Option<NaiveDate> {
    if s.len() != 10 || !s.is_ascii() || &s[4..5] != "-" || &s[7..8] != "-" {
        return None;
    }
    if !s
        .bytes()
        .enumerate()
        .all(|(i, b)| i == 4 || i == 7 || b.is_ascii_digit())
    {
        return None;
    }
    let y = s[..4].parse::<i32>().ok()?;
    if !(1..=9999).contains(&y) {
        return None;
    }
    NaiveDate::from_ymd_opt(y, s[5..7].parse().ok()?, s[8..].parse().ok()?)
}
pub fn parse(row: &Value, path: &str) -> Result<i64> {
    let tick = if let Some(v) = row.get("epochMicroseconds") {
        let s = v.as_str().ok_or_else(|| error("invalid_timestamp", path))?;
        let digits = s.strip_prefix('-').unwrap_or(s);
        if digits.is_empty()
            || !digits.bytes().all(|b| b.is_ascii_digit())
            || (digits.len() > 1 && digits.starts_with('0'))
            || s == "-0"
        {
            return Err(error("invalid_timestamp", path));
        }
        s.parse::<i64>()
            .map_err(|_| error("unsupported_clock", path))?
    } else {
        let s = row["timestampUtc"]
            .as_str()
            .ok_or_else(|| error("invalid_timestamp", path))?;
        if !s.is_ascii() {
            return Err(error("invalid_timestamp", path));
        }
        let s = s
            .strip_suffix('Z')
            .or_else(|| s.strip_suffix("+00:00"))
            .ok_or_else(|| error("invalid_timestamp", path))?;
        if s.len() < 19 || &s[10..11] != "T" || &s[13..14] != ":" || &s[16..17] != ":" {
            return Err(error("invalid_timestamp", path));
        }
        let d = date(&s[..10]).ok_or_else(|| error("invalid_timestamp", path))?;
        let n = |a: usize, b: usize| -> Result<u32> {
            let t = &s[a..b];
            if !t.bytes().all(|b| b.is_ascii_digit()) {
                return Err(error("invalid_timestamp", path));
            }
            t.parse().map_err(|_| error("invalid_timestamp", path))
        };
        let frac = if s.len() == 19 {
            ""
        } else {
            s[19..]
                .strip_prefix('.')
                .filter(|v| !v.is_empty())
                .ok_or_else(|| error("invalid_timestamp", path))?
        };
        if !frac.bytes().all(|b| b.is_ascii_digit()) || frac.bytes().skip(6).any(|b| b != b'0') {
            return Err(error("invalid_timestamp", path));
        }
        let f = format!("{:0<6}", &frac[..frac.len().min(6)])
            .parse()
            .unwrap();
        d.and_hms_micro_opt(n(11, 13)?, n(14, 16)?, n(17, 19)?, f)
            .ok_or_else(|| error("invalid_timestamp", path))?
            .and_utc()
            .timestamp_micros()
    };
    if !(-62135596800000000..=253402300799999999).contains(&tick) {
        return Err(error("unsupported_clock", path));
    }
    Ok(tick)
}
pub fn timezone(name: &str) -> Option<TimeZone> {
    let (canonical, data) = jiff_tzdb::get(name)?;
    if canonical != name {
        return None;
    }
    TimeZone::from_tz_data(data).ok()
}
pub fn local(tick: i64, tz: &TimeZone, daily: bool, path: &str) -> Result<Clock> {
    let offset = tz
        .find_local_time_type(tick.div_euclid(1_000_000))
        .map_err(|_| error("unsupported_clock", path))?
        .ut_offset();
    let localtick = tick + i64::from(offset) * 1_000_000;
    let dt = DateTime::<Utc>::from_timestamp_micros(localtick)
        .ok_or_else(|| error("unsupported_clock", path))?;
    if !(1..=9999).contains(&dt.year()) {
        return Err(error("unsupported_clock", path));
    }
    let d = dt.date_naive();
    let (midnight, end) = if daily {
        let next = d
            .succ_opt()
            .filter(|d| d.year() <= 9999)
            .ok_or_else(|| error("unsupported_clock", path))?;
        let bound = |d: NaiveDate| -> Result<i64> {
            let resolved = tz::DateTime::find(
                d.year(),
                d.month() as u8,
                d.day() as u8,
                0,
                0,
                0,
                0,
                tz.as_ref(),
            )
            .map_err(|_| error("unsupported_clock", path))?
            .unique()
            .ok_or_else(|| error("unsupported_clock", path))?
            .unix_time()
                * 1_000_000;
            if !(-62135596800000000..=253402300799999999).contains(&resolved) {
                return Err(error("unsupported_clock", path));
            }
            Ok(resolved)
        };
        (bound(d)?, bound(next)?)
    } else {
        (0, 0)
    };
    let hour = tick
        - i64::from(dt.minute() * 60 + dt.second()) * 1_000_000
        - i64::from(dt.timestamp_subsec_micros());
    let mut hour_label = format!(
        "{}T{:02}:00:00{}{:02}:{:02}",
        d,
        dt.hour(),
        if offset < 0 { '-' } else { '+' },
        offset.abs() / 3600,
        (offset.abs() % 3600) / 60
    );
    if offset % 60 != 0 {
        hour_label.push_str(&format!(":{:02}", offset.abs() % 60));
    }
    Ok(Clock {
        tick,
        date: d.to_string(),
        midnight,
        end,
        minute: dt.hour() * 60 + dt.minute(),
        weekday: dt.weekday().number_from_monday(),
        hour,
        hour_label,
    })
}
