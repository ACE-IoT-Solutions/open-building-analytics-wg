//! Immutable complete results with borrowed bounded presentation serializers.
use super::output::{Output, SEGMENT_FIELDS};
use serde::ser::{SerializeMap, SerializeSeq};
use serde::{Serialize, Serializer};
use serde_json::{json, Value};
const TRACE: [&str; 6] = [
    "timestampUtc",
    "state",
    "transitionCount",
    "rawReason",
    "operatorSuppression",
    "heldSeconds",
];
const TRUTH: [&str; 3] = ["raw", "unsuppressedConfirmed", "confirmed"];

/// Immutable complete native response with borrowed presentation views.
pub struct SzvavResultOwner {
    value: Output,
}
/// Evaluate the complete request once, retaining native refusal envelopes.
pub fn evaluate_owned_result(id: &str, raw: &str) -> Result<SzvavResultOwner, Value> {
    super::ensure_available(id)?;
    super::evaluate_typed_candidate(id, raw).map(|value| SzvavResultOwner { value })
}
/// Construct a presentation transport error without changing scientific refusals.
pub fn view_error(path: &str, message: &str) -> Value {
    json!({"code":"worker_transport","path":path,"message":message})
}
impl SzvavResultOwner {
    #[cfg(test)]
    pub(super) fn from_test_output(value: Output) -> Self {
        Self { value }
    }
    /// Serialize the unchanged complete native response on demand.
    pub fn export_json(&self) -> String {
        serde_json::to_string(&self.value).expect("native complete output")
    }
    /// Serialize metadata and the first bounded observation and segment pages.
    pub fn snapshot_json(&self) -> String {
        serde_json::to_string(&Snapshot(&self.value)).expect("native JSON view")
    }
    /// Serialize a bounded page after validating its original caller index.
    pub fn window_json(&self, section: &str, start: f64) -> Result<String, Value> {
        if section != "rows" && section != "segments" {
            return Err(view_error("/section", "Unknown native section."));
        }
        if !start.is_finite()
            || start.fract() != 0.
            || !(0. ..=9_007_199_254_740_991.).contains(&start)
        {
            return Err(view_error("/start", "Index must be a nonnegative integer."));
        }
        Ok(serde_json::to_string(&Page {
            value: &self.value,
            section,
            start,
        })
        .expect("native JSON view"))
    }
}
struct Page<'a> {
    value: &'a Output,
    section: &'a str,
    start: f64,
}
impl Serialize for Page<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut map = serializer.serialize_map(Some(2))?;
        map.serialize_entry("start", &self.start)?;
        map.serialize_entry("rows", &Rows(self))?;
        map.end()
    }
}
struct Rows<'a, 'b>(&'a Page<'b>);
impl Serialize for Rows<'_, '_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let page = self.0;
        let len = if page.section == "rows" {
            page.value.trace.timestamp_utc.len()
        } else {
            page.value.trace.segments.len()
        };
        // Preserve requested metadata, clamp separately BEFORE narrowing on wasm32.
        let start = page.start.min(len as f64) as usize;
        let end = start.saturating_add(200).min(len);
        let mut seq = serializer.serialize_seq(Some(end - start))?;
        for index in start..end {
            if page.section == "rows" {
                seq.serialize_element(&Row(page.value, index))?;
            } else {
                seq.serialize_element(&page.value.trace.segments[index])?;
            }
        }
        seq.end()
    }
}
struct Row<'a>(&'a Output, usize);
impl Serialize for Row<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let t = &self.0.trace;
        let r = &self.0.result;
        let i = self.1;
        let mut map = serializer.serialize_map(Some(9 + t.processed_means.len()))?;
        map.serialize_entry("timestampUtc", &t.timestamp_utc[i])?;
        map.serialize_entry("state", &t.state[i])?;
        map.serialize_entry("transitionCount", &t.transition_count[i])?;
        map.serialize_entry("rawReason", &t.raw_reason[i])?;
        map.serialize_entry("operatorSuppression", &t.operator_suppression[i])?;
        map.serialize_entry("heldSeconds", &t.held_seconds[i])?;
        map.serialize_entry("raw", &r.raw[i])?;
        map.serialize_entry("unsuppressedConfirmed", &r.unsuppressed_confirmed[i])?;
        map.serialize_entry("confirmed", &r.confirmed[i])?;
        for (key, values) in &t.processed_means {
            map.serialize_entry(&format!("processedMeans.{key}"), &values[i])?;
        }
        map.end()
    }
}
struct Metadata<'a>(&'a Output);
impl Serialize for Metadata<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut map = serializer.serialize_map(Some(5))?;
        map.serialize_entry("transportId", &self.0.transport_id)?;
        map.serialize_entry("policyId", &self.0.policy_id)?;
        map.serialize_entry("ruleId", &self.0.rule_id)?;
        map.serialize_entry("equipmentId", &self.0.equipment_id)?;
        map.serialize_entry("result.policyId", &self.0.result.policy_id)?;
        map.end()
    }
}
struct Snapshot<'a>(&'a Output);
impl Serialize for Snapshot<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let value = self.0;
        let mut fields: Vec<String> = TRACE.into_iter().chain(TRUTH).map(str::to_owned).collect();
        fields.extend(
            value
                .trace
                .processed_means
                .keys()
                .map(|key| format!("processedMeans.{key}")),
        );
        let segment_fields: &[&str] = if value.trace.segments.is_empty() {
            &[]
        } else {
            &SEGMENT_FIELDS
        };
        let mut map = serializer.serialize_map(Some(8))?;
        map.serialize_entry("metadata", &Metadata(value))?;
        map.serialize_entry("summary", &value.result.summary)?;
        map.serialize_entry("rowCount", &value.trace.timestamp_utc.len())?;
        map.serialize_entry("segmentCount", &value.trace.segments.len())?;
        map.serialize_entry("rowFields", &fields)?;
        map.serialize_entry("segmentFields", &segment_fields)?;
        map.serialize_entry(
            "rows",
            &Page {
                value,
                section: "rows",
                start: 0.,
            },
        )?;
        map.serialize_entry(
            "segments",
            &Page {
                value,
                section: "segments",
                start: 0.,
            },
        )?;
        map.end()
    }
}
