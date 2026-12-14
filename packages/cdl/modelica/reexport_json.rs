//! Strict raw inventory boundary before the published reader can deduplicate/fill bindings.
use super::Error;
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};

fn refs(node: &Value) -> Result<Vec<&str>, Error> {
    let Some(value) = node.get("S231:hasParameter") else {
        return Ok(vec![]);
    };
    let values = value
        .as_array()
        .ok_or_else(|| Error("raw parameter refs must be an array".into()))?;
    let mut seen = BTreeSet::new();
    let mut result = Vec::new();
    for value in values {
        let object = value
            .as_object()
            .ok_or_else(|| Error("malformed raw parameter ref".into()))?;
        if object.len() != 1 {
            return Err(Error("raw parameter ref must contain only identity".into()));
        }
        let id = value
            .get("@id")
            .and_then(Value::as_str)
            .ok_or_else(|| Error("raw parameter ref missing identity".into()))?;
        if !seen.insert(id) {
            return Err(Error("duplicate raw parameter reference".into()));
        }
        result.push(id);
    }
    Ok(result)
}
fn names<'a>(
    parent: &str,
    ids: Vec<&'a str>,
    nodes: &BTreeMap<&str, &'a Value>,
) -> Result<BTreeSet<&'a str>, Error> {
    let prefix = format!("{parent}.");
    let mut result = BTreeSet::new();
    for id in ids {
        let name = id
            .strip_prefix(&prefix)
            .filter(|name| !name.is_empty())
            .ok_or_else(|| Error("raw parameter outside root scope".into()))?;
        let node = nodes
            .get(id)
            .ok_or_else(|| Error("raw parameter node missing".into()))?;
        if node.get("@type").and_then(Value::as_str) != Some("S231:Parameter")
            || node.get("S231:value").is_none()
            || node.get("S231:value") == Some(&Value::Null)
            || node
                .get("S231:label")
                .is_some_and(|label| label.as_str() != Some(name))
        {
            return Err(Error(
                "raw parameter lacks exact name/type/declared value".into(),
            ));
        }
        result.insert(name);
    }
    Ok(result)
}
pub(super) fn check(text: &str) -> Result<(), Error> {
    let value: Value = serde_json::from_str(text).map_err(|error| Error(error.to_string()))?;
    if value
        .get("@context")
        .and_then(|context| context.get("S231"))
        .and_then(Value::as_str)
        != Some("http://data.ashrae.org/S231#")
    {
        return Err(Error("unsupported raw imported CXF context".into()));
    }
    let graph = value
        .get("@graph")
        .and_then(Value::as_array)
        .ok_or_else(|| Error("raw imported CXF needs graph".into()))?;
    let mut nodes = BTreeMap::new();
    for node in graph {
        let id = node
            .get("@id")
            .and_then(Value::as_str)
            .ok_or_else(|| Error("raw imported node missing identity".into()))?;
        if nodes.insert(id, node).is_some() {
            return Err(Error("duplicate raw imported node identity".into()));
        }
    }
    if let Some(selector) = value.get("ace:rootBlock") {
        let id = selector
            .get("@id")
            .and_then(Value::as_str)
            .ok_or_else(|| Error("invalid explicit imported root".into()))?;
        let instance = nodes
            .get(id)
            .ok_or_else(|| Error("explicit imported root absent".into()))?;
        let class_id = instance
            .get("@type")
            .and_then(Value::as_str)
            .ok_or_else(|| Error("explicit root class absent".into()))?;
        let class = nodes
            .get(class_id)
            .ok_or_else(|| Error("explicit root declaration absent".into()))?;
        let declared = names(class_id, refs(class)?, &nodes)?;
        let bound_ids = refs(instance)?;
        if !bound_ids.is_empty() && names(id, bound_ids, &nodes)? != declared {
            return Err(Error(
                "raw root parameter bindings must be complete, known defaults".into(),
            ));
        }
    } else {
        let roots: Vec<_> = nodes
            .iter()
            .filter(|(_, node)| node.get("@type").and_then(Value::as_str) == Some("S231:Block"))
            .collect();
        if roots.len() != 1 {
            return Err(Error(
                "expected one implicit published root declaration".into(),
            ));
        }
        names(roots[0].0, refs(roots[0].1)?, &nodes)?;
    }
    Ok(())
}
