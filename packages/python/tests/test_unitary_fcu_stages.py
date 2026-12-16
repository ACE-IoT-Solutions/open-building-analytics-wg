"""Source-derived admission and arithmetic controls; no detector truth oracle."""

import json
import math
import unittest
from open_building_analytics.unitary_fcu.private import evaluate_request
from open_building_analytics.unitary_fcu.admission import strict, Refusal
from open_building_analytics.unitary_fcu.science import Bank, classify


def request():
    return dict(
        transportId="oba-unitary-fcu-json-v1",
        policyId="oba-g36-fcu-sz-60s-v1",
        equipmentId="own",
        unitaryBinding=dict(
            family="fcu",
            hardwareId="own",
            heatingInstalled=True,
            coolingInstalled=True,
            proof=dict(column="proof", domain=[0, 1], scope="own", fallback=None),
            coils=dict(
                heating=dict(installed=True, commandColumn="h"),
                cooling=dict(installed=True, commandColumn="c"),
            ),
            operatorSuppression=dict(
                column="suppress", scope="condition", domain=[0, 1], missing="unknown"
            ),
            servedGroups=dict(ids=["group"], latestModeChangedColumn="mode", coverage="all"),
        ),
        timestampsUtc=[],
        columns={},
        parameters={},
        measurementWindowsSeconds={},
    )


class Units(unittest.TestCase):
    def invoke(self, q, rule="g36.fcu.fc01"):
        return evaluate_request(rule, json.dumps(q))

    def test_preflight(self):
        class Poison:
            def __str__(self):
                raise AssertionError("payload touched")

        self.assertEqual(evaluate_request("unknown", Poison())["error"]["code"], "unknown_rule")

    def test_lexical(self):
        for raw in ['{"a":1,"\\u0061":2}', '{"a":NaN}', "{} {}", '{"a":"\\ud800"}']:
            with self.subTest(raw=raw), self.assertRaises(Refusal):
                strict(raw)
        self.assertEqual(strict('{"__float__":1}')["__float__"], 1.0)
        self.assertTrue(math.isinf(strict("[1e999]")[0]))
        self.assertEqual(math.copysign(1, strict("[-1e-999]")[0]), -1)

    def test_empty_schema(self):
        q = request()
        q["columns"] = {k: [] for k in ["h", "c", "proof", "suppress", "mode"]}
        answer = self.invoke(q)
        self.assertNotIn("error", answer)
        self.assertEqual(answer["trace"]["segments"], [])
        self.assertEqual(answer["result"]["summary"]["reason"], "no_data")

    def test_parameter_precedes_clock(self):
        q = request()
        q["timestampsUtc"] = ["bad"]
        q["parameters"] = {"startupSeconds": True}
        self.assertEqual(self.invoke(q)["error"]["path"], "/parameters/startupSeconds")

    def test_shape_precedes_history_and_clock(self):
        q = request()
        q["timestampsUtc"] = ["bad"]
        q["columns"] = {"equipment_id": ["other"], "z": [{}]}
        self.assertEqual(self.invoke(q)["error"]["path"], "/columns/z/0")
        q["columns"]["z"] = [1]
        self.assertEqual(self.invoke(q)["error"]["path"], "/timestampsUtc/0")
        q["timestampsUtc"] = ["2024-02-29T00:00:17.123456Z"]
        self.assertEqual(self.invoke(q)["error"]["path"], "/columns/equipment_id/0")

    def test_clock_anchor(self):
        q = request()
        q["timestampsUtc"] = ["2024-02-29T00:00:17.123456Z", "2024-02-29T00:02:17.123456Z"]
        q["columns"] = {k: [0, 0] for k in ["h", "c", "proof", "suppress", "mode"]}
        self.assertNotIn("error", self.invoke(q))
        q["timestampsUtc"][1] = "2024-02-29T00:02:17.123457Z"
        self.assertEqual(self.invoke(q)["error"]["path"], "/timestampsUtc/1")

    def test_geometry(self):
        q = request()
        q["unitaryBinding"]["temperatureGeometry"] = dict(
            qualifiedOwnFCU=True,
            coilPath="cooling",
            returnSensor="return-station",
            supplySensor="supply-station",
            pairIncludesFan=False,
            nominalPhysicalFanRiseK=0.5,
            includedFanRiseK=1,
        )
        self.assertEqual(
            self.invoke(q)["error"]["path"], "/unitaryBinding/temperatureGeometry/includedFanRiseK"
        )

    def test_bank(self):
        b = Bank(90)
        b.hold(0, 2.0)
        self.assertFalse(b.mean(60, 4.0)["ready"])
        b.hold(60, 4.0)
        # 30 seconds at 2 plus 60 at 4, divided by 90.
        self.assertEqual(b.mean(120, 99.0)["value"], 300 / 90)
        self.assertFalse(b.mean(180, None)["ready"])
        self.assertEqual(Bank(0).mean(0, -0.0)["value"], -0.0)

    def test_max_scale(self):
        b = Bank(120.0)
        b.hold(0, 1e308)
        b.hold(60, 1e308)
        self.assertEqual(b.mean(120, 1.0)["value"], 1e308)

    def test_gap_zero_and_control_cut_integral(self):
        zero = Bank(0)
        self.assertTrue(zero.mean(120, 3.0, gap=True)["ready"])
        bank = Bank(45.0)
        bank.hold(0, 6.0)
        self.assertFalse(bank.mean(0, 6.0)["ready"])
        # Actual held coverage at an allowed 45-second cut is exactly one full window.
        self.assertEqual(bank.mean(45, 6.0)["value"], 6.0)

    def test_structural_no_fold(self):
        q = request()
        q["unitaryBinding"]["heatingInstalled"] = False
        q["unitaryBinding"]["coils"]["heating"] = {"installed": False}
        q["timestampsUtc"] = ["2024-01-01T00:00:00Z", "2024-01-01T00:01:00Z"]
        a = self.invoke(q, "g36.fcu.fc02")
        self.assertEqual(a["trace"]["segments"], [])
        self.assertEqual(a["trace"]["heldSeconds"], [60.0, 0.0])
        self.assertEqual(a["trace"]["rawReason"], ["structural_unavailable"] * 2)
        self.assertEqual(a["result"]["summary"]["status"], "not_applicable")

    def test_event_partition_reconciliation(self):
        q = request()
        q["timestampsUtc"] = ["1970-01-01T00:00:00Z", "1970-01-01T00:01:00Z"]
        q["columns"] = {
            k: [v, v]
            for k, v in dict(
                h=1.0, c=0.0, proof=1.0, suppress=0.0, mode=-100.0, S=2.0, SP=10.0
            ).items()
        }
        q["parameters"] = {"testModeStartedAt": 30.0, "modeDelaySeconds": 0.0}
        q["measurementWindowsSeconds"] = {"S": 30.0}
        a = self.invoke(q, "g36.fcu.fc02")
        self.assertNotIn("error", a)
        self.assertEqual(
            [
                (s["startOffsetSeconds"], s["endOffsetSeconds"], s["event"])
                for s in a["trace"]["segments"]
            ],
            [(0.0, 30.0, "observation"), (30.0, 60.0, "test_start")],
        )
        for name in ("activeSeconds", "coveredSeconds", "faultSeconds"):
            self.assertEqual(
                sum(s[name] for s in a["trace"]["segments"]), a["result"]["summary"][name]
            )
        self.assertEqual(len(a["result"]["raw"]), 2)

    def test_states(self):
        b = request()["unitaryBinding"]
        for h, c, state in [(1.0, 0.0, 1), (0.0, 0.0, 2), (0.0, 1.0, 3), (1.0, 1.0, 4)]:
            self.assertEqual(classify(b, {"h": h, "c": c}.get)["state"], state)
        self.assertIsNone(classify(b, {"h": True, "c": 0.0}.get)["state"])


if __name__ == "__main__":
    unittest.main()
