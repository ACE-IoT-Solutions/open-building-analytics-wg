use super::*;
pub(super) fn attributes(
    units: &cdl_model::Units,
    label: &str,
    each: bool,
    data_type: &DataType,
) -> Result<String, Error> {
    let mut attrs = Vec::new();
    let modifier = if each { "each " } else { "" };
    if let Some(iri) = units.quantity_kind.as_deref() {
        let q = quantity(iri)
            .ok_or_else(|| Error(format!("unsupported quantity kind on {label}: {iri}")))?;
        attrs.push(format!("{modifier}quantity=\"{q}\""));
    }
    if let Some(iri) = units.unit.as_deref() {
        let u = unit(iri).ok_or_else(|| Error(format!("unsupported unit on {label}: {iri}")))?;
        if matches!(data_type, DataType::Real) {
            attrs.push(format!("{modifier}unit=\"{u}\""));
        } else if u != "1" {
            return Err(Error(format!(
                "non-Real declaration {label} has a physical unit unsupported by Modelica: {iri}"
            )));
        }
    }
    if let Some(iri) = units.display_unit.as_deref() {
        let u = unit(iri)
            .ok_or_else(|| Error(format!("unsupported display unit on {label}: {iri}")))?;
        if matches!(data_type, DataType::Real) {
            attrs.push(format!("{modifier}displayUnit=\"{u}\""));
        } else if u != "1" {
            return Err(Error(format!(
                "non-Real declaration {label} has a display unit unsupported by Modelica: {iri}"
            )));
        }
    }
    if attrs.is_empty() {
        Ok(String::new())
    } else {
        Ok(format!("({})", attrs.join(", ")))
    }
}
fn quantity(iri: &str) -> Option<&'static str> {
    const QK: [&str; 2] = [
        "http://qudt.org/vocab/quantitykind/",
        "http://qudt.org/vocab/quantitykind#",
    ];
    let local = QK.iter().find_map(|base| iri.strip_prefix(base))?;
    Some(match local {
        "Temperature" | "ThermodynamicTemperature" => "ThermodynamicTemperature",
        "TemperatureDifference" => "TemperatureDifference",
        "DimensionlessRatio" | "Dimensionless" => "Dimensionless",
        "Pressure" => "Pressure",
        "VolumeFlowRate" => "VolumeFlowRate",
        "MassFlowRate" => "MassFlowRate",
        "Power" => "Power",
        "Energy" => "Energy",
        "Time" => "Time",
        _ => return None,
    })
}
pub(super) fn unit(iri: &str) -> Option<&'static str> {
    const UNIT: [&str; 2] = ["http://qudt.org/vocab/unit/", "http://qudt.org/vocab/unit#"];
    let local = UNIT.iter().find_map(|base| iri.strip_prefix(base))?;
    Some(match local {
        "DEG_C" => "degC",
        "DEG_F" => "degF",
        "K" => "K",
        "UNITLESS" => "1",
        "PERCENT" => "1",
        "PA" => "Pa",
        "KiloPA" => "kPa",
        "M-PER-SEC" => "m/s",
        "M3-PER-SEC" => "m3/s",
        "L-PER-SEC" => "l/s",
        "KiloGM-PER-SEC" => "kg/s",
        "W" => "W",
        "KiloW" => "kW",
        "SEC" => "s",
        "SEC-PER-K" => "s/K",
        "PER-K" => "1/K",
        "J-PER-KiloGM" => "J/kg",
        "PPM" => "ppm",
        "MIN" => "min",
        "HR" => "h",
        _ => return None,
    })
}

/// Preserve source parameter bounds as standard Modelica attributes.
pub(super) fn parameter_attributes(p: &cdl_model::ParameterDecl) -> Result<String, Error> {
    let unit = attributes(&p.units, &p.name, !p.dimensions.is_empty(), &p.data_type)?;
    let mut attrs = if unit.is_empty() {
        Vec::new()
    } else {
        vec![unit[1..unit.len() - 1].to_owned()]
    };
    for (name, value) in [("min", &p.min), ("max", &p.max)] {
        if let Some(v) = value {
            attrs.push(format!(
                "{} = {}",
                name,
                literal(v, &cdl_model::Library::default(), Some(&p.data_type))?
            ));
        }
    }
    Ok(if attrs.is_empty() {
        String::new()
    } else {
        format!("({})", attrs.join(", "))
    })
}
