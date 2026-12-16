use super::{admission::Request, schema};
use serde_json::{json, Value};
pub fn derive(request: &Request, row: usize) -> (Option<u8>, Value) {
    if !request.structural {
        return (
            None,
            json!({"state":null,"reason":"structural_unavailable"}),
        );
    }
    let fail = |reason| (None, json!({"state":null,"reason":reason}));
    let mut commands = [0., 0.];
    for (i, role) in ["H", "C"].iter().enumerate() {
        if let Some(column) = request.roles.get(*role) {
            let cell = request.cell(column, row);
            let Some(n) = schema::number(cell).filter(|n| (0. ..=100.).contains(n)) else {
                return fail(if cell.is_null() {
                    "missing_command"
                } else {
                    "invalid_command"
                });
            };
            commands[i] = n;
        }
    }
    let cell = request.cell(&request.roles["damper"], row);
    let Some(damper) = schema::number(cell).filter(|n| (0. ..=100.).contains(n)) else {
        return fail(if cell.is_null() {
            "missing_command"
        } else {
            "invalid_command"
        });
    };
    let cell = request.cell(&request.roles["endpoint"], row);
    let Some(endpoint) = schema::number(cell).filter(|n| (0. ..=100.).contains(n)) else {
        return fail(if cell.is_null() {
            "missing_endpoint"
        } else {
            "invalid_endpoint"
        });
    };
    let [h, c] = commands;
    let matches = [
        h > 0. && c == 0. && damper == endpoint,
        h == 0. && c == 0. && damper > endpoint && damper < 100.,
        h == 0. && c > 0. && damper == 100.,
        h == 0. && c > 0. && damper == endpoint,
    ];
    let states: Vec<_> = matches
        .iter()
        .enumerate()
        .filter_map(|(i, v)| v.then_some((i + 1) as u8))
        .collect();
    let state = match states.as_slice() {
        [] => 5,
        [state] => *state,
        _ => return fail("ambiguous_state"),
    };
    (Some(state), json!({"state":state,"reason":null}))
}
