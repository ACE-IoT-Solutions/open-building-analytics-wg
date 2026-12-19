//! PRIVATE source-authoring stages for the four original pandas sensor sweeps.
//! No public dispatcher, card admission or executable qualification yet.
//! Owned frame/coercion/index alignment and complete runner remain separate work.

mod actual_index;
mod aliases;
mod authority;
mod boolean_summary;
mod carrier;
mod clock_core;
#[path = "../cw3_primary_candidate/decimal.rs"]
mod decimal;
mod defaults;
mod declared_series;
mod datetime_alignment;
#[cfg(test)]
mod datetime_alignment_controls;
mod datetime_arithmetic;
mod datetime_index;
mod duration;
mod elapsed_history;
mod finalize;
mod fingerprint;
mod fingerprint_safe;
mod flatline;
mod flatline_compute;
#[path = "../cw3_primary_candidate/float_repr.rs"]
mod float_repr;
mod frame;
mod frame_aliases;
mod index_alignment;
mod index_epoch;
mod index_input;
mod index_labels;
mod integer_index;
mod integer_text;
mod intervals;
mod limit_input;
#[cfg(test)]
mod limit_input_controls;
mod limit_message;
mod limits;
mod mask_time;
mod naive_index;
mod named_zone;
mod numeric_diff;
#[cfg(test)]
mod numeric_diff_controls;
#[cfg(test)]
mod numeric_diff_observer;
mod object_sort;
#[cfg(test)]
mod parameter_controls;
mod parameters;
mod parameter_dict;
mod plots;
mod population;
mod population_units;
mod proof;
mod quality;
#[path = "../cw3_primary_candidate/quality_policy.rs"]
mod quality_policy;
mod quality_summary;
mod range;
mod range_compute;
mod request_identity;
mod request_static;
#[cfg(test)]
mod remaining_whole_controls;
mod record;
mod repr;
mod runner_data;
mod runner_frame;
mod runner_limits;
mod runner_parameters;
mod runner_psychrometrics;
mod runner_weather;
mod scalar;
#[cfg(test)]
mod source_controls;
mod spike;
mod spike_compute;
mod spike_runner;
#[cfg(test)]
mod spike_whole_controls;
mod spike_data;
mod spike_failure;
mod source_escape;
mod spike_comparison;
#[cfg(test)]
mod spike_comparison_controls;
mod spike_history;
mod spike_inputs;
mod spike_seam;
#[cfg(test)]
mod spike_seam_controls;
#[cfg(test)]
mod spike_seam_inputs;
#[cfg(test)]
mod spike_seam_storage;
#[cfg(test)]
mod spike_history_controls;
mod stale;
mod stale_compute;
mod sweep_index;
mod sweep_evidence;
mod sweep_label;
mod sweep_statistics;
mod sweep_output;
mod sweep_raw;
mod sweep_request;
mod sweep_publisher;
mod static_issues;
mod static_shape;
mod text;
mod timestamp_numeric;
mod timestamp_projection;
mod timezone_string;
mod tzif_assets;
mod tzif_file;
mod tzif_rule;
mod zone_calendar;
mod zone_provider;
mod types;
mod units;
mod unit_unicode;
mod unicode_decimal;
mod weather_asof;
mod wire;

// Existing handwritten primitive implementations; original CW detector/engine is
// never called. Exact source bytes and private inclusion are pinned separately.
#[path = "../cw3_primary_candidate/numeric.rs"]
mod numeric;
#[path = "../cw3_primary_candidate/parameter_float.rs"]
mod parameter_float;
#[path = "../cw3_primary_candidate/row_text.rs"]
mod row_text;
