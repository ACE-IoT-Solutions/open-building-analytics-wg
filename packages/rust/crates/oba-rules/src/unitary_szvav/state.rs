use super::{admission::Request, columns::Handle, schema};
use serde_json::{json, Value};
pub(super) struct Bindings {
    commands: [Option<Handle>; 2],
    damper: Handle,
    endpoint: Handle,
}
impl Bindings {
    pub(super) fn new(request: &Request) -> Self {
        let command = |role| request.roles.get(role).map(|_| request.role_handle(role));
        Self {
            commands: [command("H"), command("C")],
            damper: request.role_handle("damper"),
            endpoint: request.role_handle("endpoint"),
        }
    }
}
#[cfg(test)]
pub fn derive(request: &Request, row: usize) -> (Option<u8>, Value) {
    derive_bound(request, &Bindings::new(request), row)
}
pub(super) fn derive_bound(
    request: &Request,
    bindings: &Bindings,
    row: usize,
) -> (Option<u8>, Value) {
    if !request.structural {
        return (
            None,
            json!({"state":null,"reason":"structural_unavailable"}),
        );
    }
    let fail = |reason| (None, json!({"state":null,"reason":reason}));
    let mut commands = [0., 0.];
    for (i, handle) in bindings.commands.iter().enumerate() {
        if let Some(handle) = handle {
            let cell = request.cell_at(*handle, row);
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
    let cell = request.cell_at(bindings.damper, row);
    let Some(damper) = schema::number(cell).filter(|n| (0. ..=100.).contains(n)) else {
        return fail(if cell.is_null() {
            "missing_command"
        } else {
            "invalid_command"
        });
    };
    let cell = request.cell_at(bindings.endpoint, row);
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

#[cfg(test)]
mod tests {
    use super::super::{admission, integration_tests};
    use super::*;

    #[test]
    fn absent_commands_missing_bindings_and_invalid_raw_are_distinct() {
        let id = "g36.szvav.fc04";
        let mut raw = integration_tests::request();
        raw["unitaryBinding"]["heatingInstalled"] = json!(false);
        raw["unitaryBinding"]["coolingInstalled"] = json!(false);
        raw["unitaryBinding"]["coils"]["heating"] = json!({"installed":false});
        raw["unitaryBinding"]["coils"]["cooling"] = json!({"installed":false});
        let absent = admission::admit(id, &raw.to_string()).ok().unwrap();
        assert!(absent.structural);
        let mut bindings = Bindings::new(&absent);
        assert_eq!(
            derive_bound(&absent, &bindings, 0),
            (Some(5), json!({"state":5,"reason":null}))
        );
        // Private helper control: a genuinely bound-missing handle must not skip H.
        bindings.commands[0] = Some(Handle::Missing);
        assert_eq!(
            derive_bound(&absent, &bindings, 0),
            (None, json!({"state":null,"reason":"missing_command"}))
        );
        for (cell, reason) in [
            (Value::Null, "missing_command"),
            (json!("invalid"), "invalid_command"),
            (json!(true), "invalid_command"),
        ] {
            let mut raw = integration_tests::request();
            raw["columns"]["H"] = json!([cell.clone(), cell]);
            let request = admission::admit(id, &raw.to_string()).ok().unwrap();
            assert!(request.structural);
            assert_eq!(
                derive_bound(&request, &Bindings::new(&request), 0),
                (None, json!({"state":null,"reason":reason}))
            );
        }
    }
}
