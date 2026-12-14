//! Safe Modelica writer for scalar, declarative CDL composites.
//!
//! Unsupported expressions, arrays and declarations are errors, never silent omissions.
#![deny(missing_docs)]

use cdl_model::{BlockKind, DataType, Dimension, Document, Endpoint, Library, Value};
use std::collections::BTreeSet;

fn final_qualifier(value: Option<&cdl_model::Annotation>, locked: bool) -> Result<bool, Error> {
    match value {
        None => Ok(locked),
        Some(cdl_model::Annotation::Boolean(true)) => Ok(true),
        Some(cdl_model::Annotation::Boolean(false)) if !locked => Ok(false),
        Some(cdl_model::Annotation::Boolean(false)) => {
            Err(Error("final=false contradicts profile lock".into()))
        }
        _ => Err(Error("S231:isFinal must be Boolean".into())),
    }
}

#[cfg(test)]
#[path = "final_tests.rs"]
mod final_tests;

mod reexport;
mod reexport_json;

/// Re-export an imported declaration-only profile, removing exact redundant defaults only.
pub fn reexport_cxf(text: &str) -> Result<String, Error> {
    reexport_json::check(text)?;
    let document =
        cxf::from_json(text, &cxf::core_library()).map_err(|error| Error(format!("{error:?}")))?;
    to_modelica(&reexport::redundant_defaults(&document)?)
}

/// A model cannot be represented by this deliberately bounded writer.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Error(pub String);

fn identifier(s: &str) -> Result<&str, Error> {
    let mut chars = s.chars();
    if !chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        || !chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
        || [
            "model",
            "block",
            "end",
            "equation",
            "connect",
            "input",
            "output",
            "parameter",
            "Real",
            "Integer",
            "Boolean",
            "String",
            "if",
            "then",
            "else",
            "when",
            "for",
            "while",
            "package",
            "type",
            "constant",
            "annotation",
            "enumeration",
            "true",
            "false",
        ]
        .contains(&s)
    {
        return Err(Error(format!("invalid Modelica identifier: {s}")));
    }
    Ok(s)
}
fn class_name(iri: &str) -> Result<String, Error> {
    if let Some(rule) = iri.strip_prefix("urn:oba:cdl2:") {
        let name = format!("Oba_{}", rule.replace('.', "_"));
        identifier(&name)?;
        return Ok(name);
    }
    if iri == "urn:ace:s223-cdl:GeneratedControl" {
        return Ok("GeneratedControl".into());
    }
    if iri == "urn:ace:s223-cdl:SupplyAirTemperatureControl" {
        return Ok("SupplyAirTemperatureControl".into());
    }
    if iri == "https://ace-iot-solutions.github.io/ace-cdl-explorer/cxf#editor.LimPID" {
        return Err(Error(
            "private editor LimPID has no Modelica lowering".into(),
        ));
    }
    const S231: &str = "http://data.ashrae.org/S231#Buildings.Controls.OBC.CDL.";
    let tail = iri
        .strip_prefix(S231)
        .map(|path| format!("Buildings.Controls.OBC.CDL.{path}"))
        .unwrap_or_else(|| iri.rsplit(['#', '/', ':']).next().unwrap_or(iri).to_owned());
    for part in tail.split('.') {
        identifier(part)?;
    }
    if tail.is_empty() {
        return Err(Error("empty class name".into()));
    }
    Ok(tail)
}
fn elementary_class_name(iri: &str) -> Result<String, Error> {
    let name = class_name(iri)?;
    if !name.starts_with("Buildings.Controls.OBC.CDL.") {
        return Err(Error(format!(
            "elementary implementation is not a pinned S231 CDL class: {iri}"
        )));
    }
    Ok(name)
}
fn enum_name(iri: &str) -> Result<String, Error> {
    const S231_TYPES: &str = "http://data.ashrae.org/S231#Buildings.Controls.OBC.CDL.";
    if let Some(path) = iri.strip_prefix(S231_TYPES) {
        let qualified = format!("Buildings.Controls.OBC.CDL.{path}");
        for part in path.split('.') {
            identifier(part)?;
        }
        return Ok(qualified);
    }
    let tail = iri.rsplit(['#', '/', ':']).next().unwrap_or(iri);
    let name = tail.rsplit('.').next().unwrap_or(tail);
    identifier(name)?;
    Ok(name.to_owned())
}
fn dtype(t: &DataType) -> Result<String, Error> {
    match t {
        DataType::Real => Ok("Real".into()),
        DataType::Integer => Ok("Integer".into()),
        DataType::Boolean => Ok("Boolean".into()),
        DataType::String => Err(Error(
            "String requires a supported Modelica connector class".into(),
        )),
        DataType::Enumeration(id) => enum_name(&id.0),
    }
}
fn safe_expr(expr: &str) -> Result<&str, Error> {
    let mut stack = Vec::new();
    for c in expr.chars() {
        if !(c.is_ascii_alphanumeric()
            || c == '_'
            || c == ' '
            || c == '\t'
            || ".,+-*/^()[]<>=".contains(c))
        {
            return Err(Error("unsupported expression token".into()));
        }
        match c {
            '(' | '[' => stack.push(c),
            ')' if stack.pop() != Some('(') => {
                return Err(Error("unbalanced expression delimiters".into()));
            }
            ']' if stack.pop() != Some('[') => {
                return Err(Error("unbalanced expression delimiters".into()));
            }
            _ => {}
        }
    }
    if !stack.is_empty() || expr.trim().is_empty() {
        return Err(Error("invalid Modelica expression".into()));
    }
    Ok(expr.trim())
}
fn assignment_type<'a>(library: &'a Library, class_id: &str, name: &str) -> Option<&'a DataType> {
    library
        .classes
        .get(class_id)?
        .parameters
        .iter()
        .find(|p| p.name == name)
        .map(|p| &p.data_type)
}
fn dimensions(dims: &[Dimension]) -> Result<String, Error> {
    if dims.is_empty() {
        return Ok(String::new());
    }
    let parts: Result<Vec<_>, Error> = dims
        .iter()
        .map(|d| match d {
            Dimension::Size(n) if *n > 0 => Ok(n.to_string()),
            Dimension::Size(_) => Err(Error("array dimensions must be positive".into())),
            Dimension::Expr(e) => Ok(safe_expr(e)?.to_owned()),
        })
        .collect();
    Ok(format!("[{}]", parts?.join(", ")))
}
fn literal(v: &Value, library: &Library, expected: Option<&DataType>) -> Result<String, Error> {
    match v {
        Value::Real(v) if v.is_finite() => Ok(format!("{v:?}")),
        Value::Integer(v) => Ok(v.to_string()),
        Value::Boolean(v) => Ok(v.to_string()),
        Value::String(v) => Ok(format!(
            "\"{}\"",
            v.replace('\\', "\\\\")
                .replace('"', "\\\"")
                .replace('\n', "\\n")
                .replace('\r', "\\r")
                .replace('\t', "\\t")
        )),
        Value::Enum(member) => {
            identifier(member)?;
            if let Some(DataType::Enumeration(id)) = expected {
                let decl = library
                    .enumerations
                    .get(id)
                    .ok_or_else(|| Error(format!("missing enum declaration: {id}")))?;
                if !decl.members.iter().any(|m| m == member) {
                    return Err(Error(format!("{member} is not a member of enum {id}")));
                }
                return Ok(format!("{}.{}", enum_name(&id.0)?, member));
            }
            let matches: Vec<_> = library
                .enumerations
                .values()
                .filter(|e| e.members.iter().any(|m| m == member))
                .collect();
            match matches.as_slice() {
                [e] => Ok(format!("{}.{}", enum_name(&e.id.0)?, member)),
                [] => Err(Error(format!("unknown enum member: {member}"))),
                _ => Err(Error(format!("ambiguous enum member: {member}"))),
            }
        }
        Value::Array(values) => {
            let items: Result<Vec<_>, Error> = values
                .iter()
                .map(|v| literal(v, library, expected))
                .collect();
            Ok(format!("{{{}}}", items?.join(", ")))
        }
        Value::Expr(expr) => Ok(safe_expr(expr)?.into()),
        _ => Err(Error("non-finite numbers require explicit lowering".into())),
    }
}
fn endpoint(e: &Endpoint) -> Result<String, Error> {
    let connector = endpoint_connector(&e.connector)?;
    match &e.instance {
        Some(i) => Ok(format!("{}.{}", identifier(i)?, connector)),
        None => Ok(connector),
    }
}
fn endpoint_connector(text: &str) -> Result<String, Error> {
    if let Some((name, indices)) = text.split_once('[') {
        identifier(name)?;
        let indices = indices
            .strip_suffix(']')
            .ok_or_else(|| Error("invalid indexed connector".into()))?;
        let parts: Vec<_> = indices.split(',').collect();
        if parts.is_empty()
            || parts
                .iter()
                .any(|x| !matches!(x.trim().parse::<usize>(), Ok(v) if v > 0))
        {
            return Err(Error(
                "connector indices must be positive integer literals".into(),
            ));
        }
        Ok(format!(
            "{}[{}]",
            name,
            parts.iter().map(|x| x.trim()).collect::<Vec<_>>().join(",")
        ))
    } else {
        Ok(identifier(text)?.into())
    }
}
fn connector_class(t: &DataType, direction: &str) -> Result<String, Error> {
    let scalar = match t {
        DataType::Real => "Real",
        DataType::Boolean => "Boolean",
        DataType::Integer | DataType::Enumeration(_) => "Integer",
        DataType::String => return Err(Error("String connectors unsupported".into())),
    };
    Ok(format!(
        "Buildings.Controls.OBC.CDL.Interfaces.{scalar}{direction}"
    ))
}
mod units;
use units::attributes;
mod temperature;

/// Write the root composite and reachable local composite dependencies as Modelica blocks.
///
/// Standard elementary class IRIs must end in the qualified Modelica class name. This function
/// rejects unsupported constructs and validates the input document before emitting any text.
pub fn to_modelica(document: &Document) -> Result<String, Error> {
    let errors = cdl_model::validate(document);
    if !errors.is_empty() {
        return Err(Error(format!("invalid CDL document: {errors:?}")));
    }
    let root = document
        .library
        .classes
        .get(&document.root.class)
        .ok_or_else(|| Error("missing root class".into()))?;
    if root.kind != BlockKind::Composite {
        return Err(Error("root must be a composite".into()));
    }
    if !document.root.assignments.is_empty() {
        return Err(Error("root assignments require an enclosing model".into()));
    }
    let mut needed = BTreeSet::new();
    let mut queue = vec![document.root.class.0.clone()];
    while let Some(id) = queue.pop() {
        if !needed.insert(id.clone()) {
            continue;
        }
        let class = document
            .library
            .classes
            .get(id.as_str())
            .ok_or_else(|| Error(format!("missing class {id}")))?;
        if let Some(body) = &class.body {
            queue.extend(body.instances.iter().map(|i| i.class.0.clone()));
        }
    }
    let mut names = BTreeSet::new();
    let mut output = String::from("within;\n");
    for enumeration in document.library.enumerations.values() {
        if enumeration
            .id
            .0
            .starts_with("http://data.ashrae.org/S231#Buildings.Controls.OBC.CDL.")
        {
            continue;
        }
        if enumeration.members.is_empty() {
            return Err(Error(format!("empty enumeration: {}", enumeration.id)));
        }
        let name = enum_name(&enumeration.id.0)?;
        let members: Result<Vec<_>, Error> = enumeration
            .members
            .iter()
            .map(|m| {
                identifier(m)?;
                Ok(m.clone())
            })
            .collect();
        output.push_str(&format!(
            "  type {name} = enumeration({});\n",
            members?.join(", ")
        ));
    }
    for id in needed {
        let class = &document.library.classes[id.as_str()];
        if class.kind == BlockKind::Elementary {
            continue;
        }
        if class.kind != BlockKind::Composite {
            return Err(Error(
                "extension classes require a lowering implementation".into(),
            ));
        }
        let name = class_name(&id)?;
        if name.contains('.') {
            return Err(Error(
                "local composites must have unqualified class names".into(),
            ));
        }
        if !names.insert(name.clone()) {
            return Err(Error("duplicate lowered class name".into()));
        }
        output.push_str(&format!("block {name}\n"));
        for p in &class.parameters {
            output.push_str(&format!(
                "  {}parameter {} {}{}{}",
                if final_qualifier(
                    p.meta.annotations.get("S231:isFinal"),
                    class
                        .meta
                        .annotations
                        .contains_key(&format!("urn:oba:cdl:profileParameter:{}", p.name)),
                )? {
                    "final "
                } else {
                    ""
                },
                dtype(&p.data_type)?,
                identifier(&p.name)?,
                dimensions(&p.dimensions)?,
                units::parameter_attributes(p)?
            ));
            if let Some(v) = &p.default {
                output.push_str(&format!(
                    " = {}",
                    literal(v, &document.library, Some(&p.data_type))?
                ));
            }
            output.push_str(";\n");
        }
        for p in &class.constants {
            let value = p
                .default
                .as_ref()
                .ok_or_else(|| Error(format!("constant {} lacks a value", p.name)))?;
            output.push_str(&format!(
                "  constant {} {}{}{} = {};\n",
                dtype(&p.data_type)?,
                identifier(&p.name)?,
                dimensions(&p.dimensions)?,
                attributes(&p.units, &p.name, !p.dimensions.is_empty(), &p.data_type)?,
                literal(value, &document.library, Some(&p.data_type))?
            ));
        }
        for p in class.inputs.iter().chain(&class.outputs) {
            let direction = match p.direction {
                cdl_model::Direction::Input => "Input",
                cdl_model::Direction::Output => "Output",
            };
            let connector_type = connector_class(&p.data_type, direction)?;
            output.push_str(&format!(
                "  {connector_type} {}{}{};\n",
                identifier(&p.name)?,
                dimensions(&p.dimensions)?,
                attributes(
                    &temperature::public_units(p, id == document.root.class.0)?,
                    &p.name,
                    !p.dimensions.is_empty(),
                    &p.data_type,
                )?
            ));
        }
        let body = class
            .body
            .as_ref()
            .ok_or_else(|| Error("missing composite body".into()))?;
        for i in &body.instances {
            if !i.connectors.is_empty() || !i.parameters.is_empty() {
                return Err(Error("instance interface overrides unsupported".into()));
            }
            let bindings: Result<Vec<_>, Error> = i
                .assignments
                .iter()
                .map(|a| {
                    Ok(format!(
                        "{} = {}",
                        identifier(&a.name)?,
                        literal(
                            &a.value,
                            &document.library,
                            assignment_type(&document.library, &i.class.0, &a.name)
                        )?
                    ))
                })
                .collect();
            let bindings = bindings?;
            output.push_str(&format!(
                "  {} {}{};\n",
                match document.library.classes.get(&i.class).map(|c| c.kind) {
                    Some(BlockKind::Elementary) => elementary_class_name(&i.class.0)?,
                    Some(BlockKind::Composite) => class_name(&i.class.0)?,
                    _ =>
                        return Err(Error(format!(
                            "instance class has no supported lowering: {}",
                            i.class
                        ))),
                },
                identifier(&i.name)?,
                if bindings.is_empty() {
                    String::new()
                } else {
                    format!("({})", bindings.join(", "))
                }
            ));
        }
        output.push_str("equation\n");
        for wire in &body.connections {
            if id == document.root.class.0 {
                if let Some(equation) = temperature::connection(class, wire)? {
                    output.push_str(&format!("  {equation};\n"));
                    continue;
                }
            }
            output.push_str(&format!(
                "  connect({}, {});\n",
                endpoint(&wire.a)?,
                endpoint(&wire.b)?
            ));
        }
        output.push_str("  annotation(uses(Buildings(version=\"15.0.0\")));\n");
        output.push_str(&format!("end {name};\n\n"));
    }

    Ok(output)
}
