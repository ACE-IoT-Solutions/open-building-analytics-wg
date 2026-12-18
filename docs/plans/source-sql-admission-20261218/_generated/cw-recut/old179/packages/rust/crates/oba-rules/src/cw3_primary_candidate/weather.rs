//! PRIVATE exact-microtick weather science. No dataframe sorting/alias inference.
//! Values are numeric source-unit internal observations; SI binding is explicit.

pub(crate) struct Alignment {
    pub name: String,
    pub usable: Vec<Option<f64>>,
    pub latest: Vec<Option<f64>>,
    pub age_micros: Vec<Option<i128>>,
}

#[derive(Debug, PartialEq, Eq)]
pub(crate) enum Error {
    ClockOrder,
    Shape,
    DuplicateColumn,
}

fn ordered(ticks: &[i64]) -> bool {
    ticks.windows(2).all(|pair| pair[0] < pair[1])
}

pub(crate) fn asof(
    targets: &[i64],
    weather_ticks: &[i64],
    columns: &[(String, Vec<Option<f64>>)],
) -> Result<Vec<Alignment>, Error> {
    if !ordered(targets) || !ordered(weather_ticks) {
        return Err(Error::ClockOrder);
    }
    for (index, (name, values)) in columns.iter().enumerate() {
        if values.len() != weather_ticks.len() {
            return Err(Error::Shape);
        }
        if columns[..index].iter().any(|(other, _)| other == name) {
            return Err(Error::DuplicateColumn);
        }
    }
    let mut result = Vec::with_capacity(columns.len());
    for (name, values) in columns {
        // Fresh per-column scan. Missing rows do not replace its latest known
        // observation; computed IEEE infinity is not silently reclassified here.
        let mut observations = weather_ticks
            .iter()
            .zip(values)
            .filter_map(|(time, value)| {
                value
                    .filter(|value| !value.is_nan())
                    .map(|value| (*time, value))
            })
            .peekable();
        let mut last = None;
        let mut aligned = Alignment {
            name: name.clone(),
            usable: Vec::with_capacity(targets.len()),
            latest: Vec::with_capacity(targets.len()),
            age_micros: Vec::with_capacity(targets.len()),
        };
        for target in targets {
            while observations.peek().is_some_and(|(time, _)| time <= target) {
                last = observations.next();
            }
            match last {
                Some((time, value)) => {
                    let age = i128::from(*target) - i128::from(time);
                    debug_assert!(age >= 0);
                    aligned.usable.push((age <= 1_500_000_000).then_some(value));
                    aligned.latest.push(Some(value));
                    aligned.age_micros.push(Some(age));
                }
                None => {
                    aligned.usable.push(None);
                    aligned.latest.push(None);
                    aligned.age_micros.push(None);
                }
            }
        }
        result.push(aligned);
    }
    Ok(result)
}

pub(crate) fn fill_owned(
    owned: &[Option<f64>],
    aligned: &[Option<f64>],
) -> Result<Vec<Option<f64>>, Error> {
    if owned.len() != aligned.len() {
        return Err(Error::Shape);
    }
    Ok(owned
        .iter()
        .zip(aligned)
        .map(|(own, weather)| {
            own.filter(|value| !value.is_nan())
                .or_else(|| weather.filter(|value| !value.is_nan()))
        })
        .collect())
}
