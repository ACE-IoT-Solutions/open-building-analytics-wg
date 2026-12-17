//! PRIVATE primary pandas-compatible CW3 stages, separate from SQL aggregates.
//! Internal numeric science shared by the unavailable dedicated facade.
//! Generic dataframe/laboratory carriers remain cfg(test)-only.
#[cfg(test)]
mod arithmetic;
pub(crate) mod decimal;
pub(crate) mod engine;
#[cfg(test)]
mod engine_tests;
#[cfg(test)]
mod float_repr;
#[cfg(test)]
mod frame;
#[cfg(test)]
mod numeric;
#[cfg(test)]
mod parameter_float;
pub(crate) mod physical;
#[cfg(test)]
mod predicates;
pub(crate) mod quality;
pub(crate) mod quality_policy;
pub(crate) mod raw;
pub(crate) mod reduction;
pub(crate) mod resolved;
#[cfg(test)]
mod row_text;
#[cfg(test)]
mod scalar;
pub(crate) mod summary;
pub(crate) mod time;
pub(crate) mod weather;
pub(crate) mod weather_math;

#[cfg(test)]
mod tests;

#[cfg(test)]
mod dto_tests;

#[cfg(test)]
mod row_text_tests;

#[cfg(test)]
mod numeric_tests;

#[cfg(test)]
mod arithmetic_tests;

#[cfg(test)]
mod parameter_float_tests;

#[cfg(test)]
mod predicate_tests;

#[cfg(test)]
mod physical_tests;

#[cfg(test)]
mod resolved_tests;

#[cfg(test)]
mod summary_tests;

#[cfg(test)]
mod weather_math_tests;

#[cfg(test)]
mod weather_tests;

#[cfg(test)]
mod raw_tests;

#[cfg(test)]
mod quality_tests;

#[cfg(test)]
mod hand_tests;
