//! Nonsemantic graph names and deterministic editor placement hints.
use cdl_model::{Annotation, ClassId, Document};
pub fn decorate(mut document: Document) -> Document {
    let old = document.root.class.clone();
    let new: ClassId = old.0.replace(":cdl1:", ":cdl2:").into();
    let mut class = document.library.classes.shift_remove(&old).unwrap();
    class.id = new.clone();
    class.meta.description=Some("Generated from the typed OBA S4 logic and explicit pipeline; only standard elementary CDL blocks.".into());
    let mut depths = std::collections::BTreeMap::new();
    for node in &class.body.as_ref().unwrap().instances {
        depths.insert(node.name.clone(), 0_u32);
    }
    // Source-order edges yield stable bounded hints; stateful feedback does not recurse.
    for _ in 0..16 {
        let old_depths = depths.clone();
        for edge in &class.body.as_ref().unwrap().connections {
            let a = edge.a.to_string();
            let b = edge.b.to_string();
            let a = a.split('.').next().unwrap();
            let b = b.split('.').next().unwrap();
            if a != b && depths.contains_key(b) {
                if let Some(d) = old_depths.get(a) {
                    depths.insert(b.into(), (*d + 1).min(16));
                }
            }
        }
    }
    // The editor scene uses 280px nodes; reserve room for ports, equations and wires.
    let mut rows = std::collections::BTreeMap::new();
    for node in &mut class.body.as_mut().unwrap().instances {
        let column = depths[&node.name];
        let row = rows.entry(column).or_insert(0_u32);
        node.meta.annotations.insert(
            "urn:oba:layout:x".into(),
            Annotation::Real(f64::from(column) * 400.),
        );
        node.meta.annotations.insert(
            "urn:oba:layout:y".into(),
            Annotation::Real(f64::from(*row) * 300.),
        );
        *row += 1;
    }
    document.library.classes.insert(new.clone(), class);
    document.root.class = new;
    document
}
