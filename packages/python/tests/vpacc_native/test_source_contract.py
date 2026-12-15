"""Small independent source-derived checks; no held or repository evidence."""

import json
import unittest
from datetime import datetime, timedelta, timezone

import pandas as pd

from open_building_analytics.vpacc import VPACCError as Refusal
from open_building_analytics.vpacc.evaluate import evaluate_candidate, evaluate_wire
from open_building_analytics.vpacc.public import evaluate_request as process
from open_building_analytics.vpacc.admission import CHANNELS, POLICY


def binding(channel="vpacc.airflow"):
    cfg = CHANNELS[channel]
    return {
        "policyId": POLICY,
        "channel": channel,
        "hardwareId": "01",
        "structural": dict.fromkeys(cfg["flags"], True),
        "occupancyEncoding": {"kind": "boolean"},
        "roles": {
            role: {"column": col, "unit": unit}
            for (role, col), unit in zip(cfg["roles"].items(), cfg["units"])
        },
        "temperaturePair": {
            "kind": "own-reheat-path",
            "description": "Own path",
            "servingAhuId": None,
        },
        "calibration": {
            "hardwareId": "01",
            "channel": channel,
            "errorDefinition": cfg["error"],
            "quantity": cfg["quantity"],
            "unit": cfg["unit"],
            "cadenceSeconds": 60,
            "mu": 0,
            "sigma": 1,
            "kPlus": 0,
            "kMinus": 0,
            "hPlus": 1,
            "hMinus": 1,
            "provenance": {
                "kind": "educational-hand-fixture",
                "trainingInterval": "toy",
                "estimator": "hand arithmetic",
            },
        },
    }


def wire(channel="vpacc.airflow", n=63):
    start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    columns = {column: [0.0] * n for role, column in CHANNELS[channel]["roles"].items()}
    columns["terminal_occupied_operation_status"] = [True] * n
    return {
        "timestamps": [(start + timedelta(minutes=i)).isoformat() for i in range(n)],
        "equipment_ids": ["01"] * n,
        "columns": columns,
    }


def execute(channel, frame, b=None, params=None):
    return evaluate_wire(channel, frame, params, vpacc_binding=b or binding(channel))


class SourceExperiments(unittest.TestCase):
    def test_current_row_strict_crossing_and_endpoint(self):
        f = wire()
        f["columns"]["terminal_air_volume_flow_rate"] = [1.0] * 63
        out = execute("vpacc.airflow", f)
        self.assertEqual(out["raw"][-3:], [False, True, True])
        self.assertEqual(out["diagnostics"]["upperCusum"][-3:], [1, 2, 3])
        self.assertEqual(out["diagnostics"]["upperCrossing"][-3:], [False, True, False])
        self.assertEqual(out["summary"]["faultSeconds"], 60)
        self.assertEqual(out["summary"]["coveredSeconds"], 120)
        self.assertEqual(out["diagnostics"]["validSampleCount"], 3)

    def test_endpoint_alarm_creates_no_future_hold(self):
        f = wire(n=62)
        f["columns"]["terminal_air_volume_flow_rate"] = [1.0] * 62
        out = execute("vpacc.airflow", f)
        self.assertTrue(out["raw"][-1])
        self.assertEqual(out["summary"]["status"], "pass")
        self.assertEqual(out["summary"]["faultSeconds"], 0)

    def test_gap_reset_and_no_hold(self):
        f = wire(n=62)
        f["timestamps"][-1] = "2024-01-01T01:02:00Z"
        out = execute("vpacc.airflow", f)
        self.assertEqual(out["diagnostics"]["resetReasons"][-1], ["clock_gap", "occupied_warmup"])
        self.assertEqual(out["diagnostics"]["occupiedElapsedMicroseconds"][-1], "0")
        self.assertEqual(out["summary"]["coveredSeconds"], 0)

    def test_missing_channel_repair_retains_occupied_clock(self):
        f = wire()
        f["columns"]["terminal_air_volume_flow_rate"][-3:] = [None, 2.0, 2.0]
        out = execute("vpacc.airflow", f)
        self.assertEqual(out["raw"][-3:], [None, True, True])
        self.assertEqual(out["diagnostics"]["occupiedElapsedMicroseconds"][-2], "3660000000")

    def test_zone_cold_negative_and_inversion(self):
        ch = "vpacc.zone-temperature"
        f = wire(ch)
        f["columns"]["zone_air_temperature"] = [18.0] * 63
        f["columns"]["zone_heating_temperature_setpoint"] = [20.0] * 63
        f["columns"]["zone_cooling_temperature_setpoint"] = [24.0] * 63
        out = execute(ch, f)
        self.assertEqual(out["diagnostics"]["error"][-1], -2.0)
        self.assertEqual(out["diagnostics"]["lowerCusum"][-1], -6.0)
        f["columns"]["zone_heating_temperature_setpoint"][-1] = 25
        self.assertEqual(execute(ch, f)["diagnostics"]["rowReason"][-1], "input_ineligible")

    def test_reheat_open_skips_missing_temperatures(self):
        ch = "vpacc.reheat-differential"
        f = wire(ch)
        for key in [
            "terminal_reheat_entering_air_temperature_reference",
            "terminal_reheat_leaving_air_temperature_reference",
        ]:
            f["columns"][key] = [None] * 63
        f["columns"]["terminal_reheat_position_command"] = [1.0] * 63
        out = execute(ch, f)
        self.assertEqual(out["raw"][-1], False)
        self.assertEqual(out["diagnostics"]["error"][-1], 0)
        self.assertIsNone(out["diagnostics"]["normalizedScore"][-1])
        self.assertEqual(out["diagnostics"]["resetReasons"][-1], ["commanded_open_reset"])

    def test_order_and_structural_omission(self):
        b = binding()
        b["structural"]["pressureIndependent"] = False
        b["roles"] = b["calibration"] = None
        self.assertEqual(
            execute("vpacc.airflow", None, b)["summary"]["reason"], "structural_unavailable"
        )
        with self.assertRaises(Refusal) as ctx:
            execute("vpacc.airflow", None, b, {"coverageFloor": True})
        self.assertEqual(
            (ctx.exception.code, ctx.exception.path), ("invalid_parameter", "/params/coverageFloor")
        )

    def test_late_arithmetic_retains_facts_and_atomic_peaks(self):
        b = binding()
        b["calibration"].update(kMinus=1.7e308)
        f = wire()
        f["columns"]["terminal_air_volume_flow_rate"] = [1.0e308] * 63
        out = execute("vpacc.airflow", f, b)
        self.assertEqual(out["diagnostics"]["error"][-1], 1e308)
        self.assertEqual(out["diagnostics"]["normalizedScore"][-1], 1e308)
        self.assertEqual(out["diagnostics"]["upperPeak"], 0)
        self.assertEqual(out["diagnostics"]["upperCusum"][-1], 0)
        self.assertEqual(out["diagnostics"]["rowReason"][-1], "arithmetic_unavailable")

    def test_transport_lazy_numbers_and_signed_underflow(self):
        request = {"ruleId": "vpacc.airflow", "frame": wire(), "vpaccBinding": binding()}
        text = json.dumps(request)
        text = text.replace('"mu": 0', '"mu": -1e-999')
        self.assertIn("raw", process(text))
        self.assertEqual(
            process('{"ruleId":"unknown","params":{"coverageFloor":1e999}}')["error"],
            {"code": "unknown_rule", "path": "/ruleId"},
        )
        self.assertEqual(process('{"ruleId":"unknown","x":NaN}')["error"]["path"], "")

    def test_dataframe_original_index_and_precision_guard(self):
        f = wire(n=1)
        df = pd.DataFrame(
            {**f["columns"], "equipment_id": f["equipment_ids"], "timestamp_utc": f["timestamps"]},
            index=f["timestamps"],
        )
        self.assertEqual(
            evaluate_candidate("vpacc.airflow", df, vpacc_binding=binding())["summary"]["reason"],
            "no_active_time",
        )
        df.index = pd.DatetimeIndex(["2024-01-01T00:00:00.000000001Z"])
        with self.assertRaises(Refusal) as ctx:
            evaluate_candidate("vpacc.airflow", df, vpacc_binding=binding())
        self.assertEqual(ctx.exception.path, "/frame/timestamps/0")

    def test_clock_calendar_domain_and_fractional_origin(self):
        f = wire(n=2)
        f["timestamps"] = ["0001-01-01T00:00:00,000001000Z", "0001-01-01T00:01:00.000001Z"]
        self.assertEqual(execute("vpacc.airflow", f)["summary"]["activeSeconds"], 60)
        f["timestamps"][1] = "0001-01-01T00:01:00.000001001Z"
        with self.assertRaises(Refusal) as ctx:
            execute("vpacc.airflow", f)
        self.assertEqual(ctx.exception.path, "/frame/timestamps/1")

    def test_role_before_deferred_calibration_and_identity_before_clock(self):
        b = binding()
        b["roles"]["flow"]["unit"] = "other"
        b["calibration"] = None
        with self.assertRaises(Refusal) as ctx:
            execute("vpacc.airflow", None, b)
        self.assertEqual(
            (ctx.exception.code, ctx.exception.path),
            ("invalid_binding", "/vpaccBinding/roles/flow/unit"),
        )
        f = wire(n=1)
        f["equipment_ids"][0] = "1"
        f["timestamps"][0] = "bad"
        with self.assertRaises(Refusal) as ctx:
            execute("vpacc.airflow", f)
        self.assertEqual(ctx.exception.path, "/frame/equipment_ids/0")

    def test_positive_coverage_branch_exhausts_unknown_reasons(self):
        f = wire(n=65)
        f["columns"]["terminal_occupied_operation_status"][-3:] = [None, None, None]
        out = execute("vpacc.airflow", f, params={"coverageFloor": 1.0})
        self.assertEqual(out["summary"]["reason"], "insufficient_coverage")
        self.assertEqual(out["diagnostics"]["unknownOccupancySeconds"], 120)


if __name__ == "__main__":
    unittest.main(verbosity=2)
