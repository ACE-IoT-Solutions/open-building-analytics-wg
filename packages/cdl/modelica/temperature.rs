//! Public units and affine conversions are authored in the shared CXF graph.
use super::*;
use cdl_model::{BlockClass, Connection, Connector, Units};
pub(super) fn public_units(port: &Connector, _is_root: bool) -> Result<Units, Error> {
    Ok(port.units.clone())
}
pub(super) fn connection(_class: &BlockClass, _wire: &Connection) -> Result<Option<String>, Error> {
    Ok(None)
}
