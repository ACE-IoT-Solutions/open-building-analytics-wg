//! Blind scalar/configuration/clock controls. No FDD histories or expected verdicts.
use crate::aircx::native::{
    boundary::{self, PROFILE},
    clock, numeric,
};
use serde_json::{json, Value};
fn cohort(name: &str, unit: &str) -> Value {
    json!({"cohortId":name,"unit":unit,"members":[{"memberId":name,"equipmentId":"owned-device","column":name,"provenance":"commissioned scope"}],"scopeProvenance":"commissioned scope"})
}
pub(crate) fn binding(id: &str, group: &str) -> Value {
    let mut b = json!({"profileId":PROFILE,"conditionId":id,"groupId":group,"equipmentId":"plant","identityColumn":"identity","reportingTimezone":"America/New_York","intendedSamplePeriodSeconds":60.0,"scopeProvenance":"commissioned scope","proof":{"kind":"status-any","cohort":cohort("status","1")},"cohorts":{}});
    let fields = match group {
        "airside" => vec![
            ("supplyTemperature", "°C"),
            ("ductPressure", "Pa"),
            ("zoneDampers", "%"),
            ("zoneReheat", "%"),
        ],
        "hot-water" => vec![
            ("loopPressure", "Pa"),
            ("supplyWaterTemperature", "°C"),
            ("returnWaterTemperature", "°C"),
            ("pumpCommands", "%"),
            ("outdoorTemperature", "°C"),
        ],
        _ => vec![
            ("outdoorTemperature", "°C"),
            ("returnTemperature", "°C"),
            ("mixedTemperature", "°C"),
            ("coolingCommand", "%"),
            ("outdoorDamperCommand", "%"),
        ],
    };
    for (f, u) in fields {
        b["cohorts"][f] = cohort(f, u);
    }
    if group == "economizer" {
        b["economizerMethod"] = json!("differential-dry-bulb");
    } else {
        b["optionalTargets"] = if group == "airside" {
            json!({"supplyTemperatureTarget":{"kind":"absent","reason":"not commissioned"},"ductPressureTarget":{"kind":"absent","reason":"not commissioned"}})
        } else {
            json!({"loopPressureTarget":{"kind":"absent","reason":"not commissioned"},"supplyWaterTemperatureTarget":{"kind":"absent","reason":"not commissioned"}})
        };
    }
    if id == "aircx.air.unoccupied-fan-operation" {
        b["schedule"] = json!({"weekly":{"1":[],"2":[],"3":[],"4":[],"5":[],"6":[],"7":[]},"dateExceptions":{}});
    }
    b
}
pub(crate) fn empty_frame(b: &Value) -> Value {
    let mut columns = vec![json!("identity"), json!("status")];
    for k in b["cohorts"].as_object().unwrap().keys() {
        columns.push(json!(k));
    }
    json!({"columns":columns,"rows":[]})
}
#[test]
fn all_condition_empty_configuration_admission() {
    let specs: Value = serde_json::from_str(include_str!("../data/conditions.json")).unwrap();
    for (id, s) in specs.as_object().unwrap() {
        let b = binding(id, s["groupId"].as_str().unwrap());
        let f = empty_frame(&b);
        let r = boundary::admit(id, &f, &b, None).unwrap();
        assert!(r.clocks.is_empty());
        assert!(r.rows.is_empty());
    }
}
#[test]
fn economizer_selector_distinguishes_unsupported_method_from_wrong_kind() {
    let id = "aircx.econ.insufficient-economizing";
    for (method, code) in [
        (json!("unsupported-method"), "unsupported_topology"),
        (Value::Null, "invalid_configuration"),
        (json!(42), "invalid_configuration"),
    ] {
        let mut b = binding(id, "economizer");
        b["economizerMethod"] = method;
        let error = boundary::configure(id, &b, Some(&json!({"unknown": true})))
            .err()
            .unwrap();
        assert_eq!(error, (code, "/binding/economizerMethod".into()));
    }
}
#[test]
fn reserved_identity_precedes_parameters_and_columns() {
    let id = "aircx.air.low-sat";
    let mut b = binding(id, "airside");
    b["cohorts"]["zoneReheat"]["members"][0]["column"] = json!("identity");
    let err = boundary::admit(id, &json!({}), &b, Some(&json!({"unknown":true})))
        .err()
        .unwrap();
    assert_eq!(
        err,
        (
            "invalid_configuration",
            "/binding/cohorts/zoneReheat/members/0/column".into()
        )
    );
}
#[test]
fn parameters_are_selected_and_finite() {
    let id = "aircx.hw.low-water-delta-t";
    let b = binding(id, "hot-water");
    let f = empty_frame(&b);
    let err = boundary::admit(id, &f, &b, Some(&json!({"trackingAllowance":10})))
        .err()
        .unwrap();
    assert_eq!(err.1, "/parameters/trackingAllowance");
    let err = boundary::admit(id, &f, &b, Some(&json!({"minimumSamples":true})))
        .err()
        .unwrap();
    assert_eq!(err.1, "/parameters/minimumSamples");
    let r = boundary::admit(id, &f, &b, None).unwrap();
    assert_eq!(r.parameters["analysisWindowSeconds"], 7200.0);
    assert_eq!(r.parameters["minimumSamples"], 20.0);
}
#[test]
fn independent_default_coordinate_bits() {
    let controls: Value =
        serde_json::from_str(include_str!("../data/scalar-default-controls.json")).unwrap();
    for row in controls.as_array().unwrap() {
        let nominal = row["sourceDefaultLiteral"]
            .as_str()
            .unwrap()
            .parse()
            .unwrap();
        let canonical = numeric::inverse(nominal, row["sourceUnit"].as_str().unwrap());
        assert_eq!(
            format!("{:016x}", canonical.to_bits()),
            row["canonicalDefaultBits"].as_str().unwrap()
        );
        let group = if row["sourceUnit"] == "psi" {
            "hot-water"
        } else {
            "airside"
        };
        let effective =
            numeric::convert(canonical, row["canonicalUnit"].as_str().unwrap(), group).unwrap();
        assert_eq!(
            format!("{:016x}", effective.to_bits()),
            row["effectiveWireBits"].as_str().unwrap()
        );
    }
}
#[test]
fn exact_clock_and_calendar_controls() {
    assert_eq!(jiff_tzdb::VERSION, Some("2025b"));
    let tick = clock::parse(
        &json!({"timestampUtc":"2024-03-10T07:30:00.000001000Z"}),
        "/clock",
    )
    .unwrap();
    assert_eq!(tick, 1710055800000001);
    let c = clock::local(
        tick,
        &clock::timezone("America/New_York").unwrap(),
        true,
        "/clock",
    )
    .unwrap();
    assert_eq!(c.end - c.midnight, 23 * 3_600_000_000);
    assert_eq!(c.minute, 210);
    let a = clock::parse(&json!({"timestampUtc":"2024-11-03T05:30:00Z"}), "/clock").unwrap();
    let b = clock::parse(&json!({"timestampUtc":"2024-11-03T06:30:00Z"}), "/clock").unwrap();
    let a = clock::local(
        a,
        &clock::timezone("America/New_York").unwrap(),
        true,
        "/clock",
    )
    .unwrap();
    let b = clock::local(
        b,
        &clock::timezone("America/New_York").unwrap(),
        true,
        "/clock",
    )
    .unwrap();
    assert_ne!(a.hour, b.hour);
    assert_ne!(a.hour_label, b.hour_label);
    assert_eq!(a.end - a.midnight, 25 * 3_600_000_000);
    for s in [
        "2024-03-10T07:30:00.000001001Z",
        "2023-02-29T00:00:00Z",
        "2024-01-01T00:00:00-00:00",
        "2024-01-01T00:00:60Z",
    ] {
        assert!(clock::parse(&json!({"timestampUtc":s}), "/clock").is_err());
    }
    for s in ["-0", "01", "+1", " 1"] {
        assert!(clock::parse(&json!({"epochMicroseconds":s}), "/clock").is_err());
    }
}
#[test]
fn far_future_and_historical_integer_clock_controls() {
    // IANA2025b New York footer EST5EDT,M3.2.0,M11.1.0: January standard, July daylight.
    let ny = clock::timezone("America/New_York").unwrap();
    for (date, minute) in [
        ("2500-01-01T12:00:00Z", 420),
        ("2500-07-01T12:00:00Z", 480),
        ("9999-01-01T12:00:00Z", 420),
        ("9999-07-01T12:00:00Z", 480),
    ] {
        let tick = clock::parse(&json!({"timestampUtc":date}), "/clock").unwrap();
        let local = clock::local(tick, &ny, true, "/clock").unwrap();
        assert_eq!(local.minute, minute);
        assert_eq!(local.end - local.midnight, 86_400_000_000);
    }
    // Pinned IANA America/New_York LMT is -17762 seconds before 1883 standardization.
    let tick = clock::parse(&json!({"timestampUtc":"1880-01-01T12:00:00Z"}), "/clock").unwrap();
    let local = clock::local(tick, &ny, false, "/clock").unwrap();
    assert_eq!(local.hour_label, "1880-01-01T07:00:00-04:56:02");
    assert_eq!(tick - local.hour, 238_000_000);
    let utc = clock::timezone("UTC").unwrap();
    for (tick, date) in [
        (-62135596800000000, "0001-01-01"),
        (253402300799999999, "9999-12-31"),
    ] {
        assert_eq!(
            clock::local(tick, &utc, false, "/clock").unwrap().date,
            date
        );
    }
    assert!(clock::local(253402300799999999, &utc, true, "/clock").is_err());
}
