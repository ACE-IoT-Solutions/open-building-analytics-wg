//! Immutable complete results with borrowed bounded presentation serializers.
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
pub struct FcuResultOwner {
    value: Value,
}
/// Evaluate the complete request once, retaining native refusal envelopes.
pub fn evaluate_owned_result(id: &str, raw: &str) -> Result<FcuResultOwner, Value> {
    let value = super::evaluate_request(id, raw);
    if value.get("error").is_some() {
        Err(value)
    } else {
        Ok(FcuResultOwner { value })
    }
}
/// Construct a presentation transport error without changing scientific refusals.
pub fn view_error(path: &str, message: &str) -> Value {
    json!({"code":"worker_transport","path":path,"message":message})
}
impl FcuResultOwner {
    /// Serialize the unchanged complete native response on demand.
    pub fn export_json(&self) -> String {
        self.value.to_string()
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
    value: &'a Value,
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
        let values = if page.section == "rows" {
            &page.value["trace"]["timestampUtc"]
        } else {
            &page.value["trace"]["segments"]
        };
        let len = values.as_array().expect("native array").len();
        // Preserve requested metadata, clamp separately BEFORE narrowing on wasm32.
        let start = page.start.min(len as f64) as usize;
        let end = start.saturating_add(200).min(len);
        let mut seq = serializer.serialize_seq(Some(end - start))?;
        for index in start..end {
            if page.section == "rows" {
                seq.serialize_element(&Row(page.value, index))?;
            } else {
                seq.serialize_element(&values[index])?;
            }
        }
        seq.end()
    }
}
struct Row<'a>(&'a Value, usize);
impl Serialize for Row<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let means = self.0["trace"]["processedMeans"]
            .as_object()
            .expect("native means");
        let mut map = serializer.serialize_map(Some(9 + means.len()))?;
        for key in TRACE {
            map.serialize_entry(key, &self.0["trace"][key][self.1])?;
        }
        for key in TRUTH {
            map.serialize_entry(key, &self.0["result"][key][self.1])?;
        }
        for (key, values) in means {
            map.serialize_entry(&format!("processedMeans.{key}"), &values[self.1])?;
        }
        map.end()
    }
}
struct Metadata<'a>(&'a Value);
impl Serialize for Metadata<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut map = serializer.serialize_map(Some(5))?;
        for key in ["transportId", "policyId", "ruleId", "equipmentId"] {
            map.serialize_entry(key, &self.0[key])?;
        }
        map.serialize_entry("result.policyId", &self.0["result"]["policyId"])?;
        map.end()
    }
}
struct Snapshot<'a>(&'a Value);
impl Serialize for Snapshot<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let value = self.0;
        let mut fields: Vec<String> = TRACE.into_iter().chain(TRUTH).map(str::to_owned).collect();
        fields.extend(
            value["trace"]["processedMeans"]
                .as_object()
                .expect("native means")
                .keys()
                .map(|key| format!("processedMeans.{key}")),
        );
        let segment_fields: Vec<_> = value["trace"]["segments"][0]
            .as_object()
            .map(|o| o.keys().collect())
            .unwrap_or_default();
        let mut map = serializer.serialize_map(Some(8))?;
        map.serialize_entry("metadata", &Metadata(value))?;
        map.serialize_entry("summary", &value["result"]["summary"])?;
        map.serialize_entry(
            "rowCount",
            &value["trace"]["timestampUtc"]
                .as_array()
                .expect("native array")
                .len(),
        )?;
        map.serialize_entry(
            "segmentCount",
            &value["trace"]["segments"]
                .as_array()
                .expect("native array")
                .len(),
        )?;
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
