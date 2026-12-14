"""Actual process-level admission checks; all expected outcomes are literal."""

import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from packages.cdl.transport import cards, csv_frames, read_json
from packages.cdl.runner import digest

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]

FC1_HEADER = "timestamp_utc,discharge_air_static_pressure,discharge_air_static_pressure_setpoint,supply_fan_speed_command,supply_fan_operating_status,zone_group_mode_last_changed_at\n"
FC1_ROWS = "2026-01-01T00:00:00Z,200,250,100,1,0\n2026-01-01T00:01:00Z,200,250,100,1,0\n"


class Cli(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.here = Path(self.temp.name)
        self.input = self.here / "input.csv"
        self.input.write_text(FC1_HEADER + FC1_ROWS)
        self.overrides = self.here / "params.json"
        self.overrides.write_text('{"smoothingSeconds":0,"confirmationSeconds":0}')
        self.out = self.here / "actual.json"

    def call(self, extra=(), command="run", binary=None):
        args = [
            sys.executable,
            "-m",
            "packages.cdl.runner",
            "--root",
            str(ROOT),
            "--artifacts",
            str(self.here / "artifacts"),
        ]
        if binary:
            args += ["--binary", str(binary)]
        args += [command]
        if command == "run":
            args += [
                "--rule",
                "g36.mzvav.fc01",
                "--input",
                str(self.input),
                "--params",
                str(self.overrides),
                "--out",
                str(self.out),
            ]
        else:
            args += ["--out", str(self.out)]
        return subprocess.run(args + list(extra), capture_output=True, text=True, check=False)

    def error(self, process, code):
        self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
        self.assertEqual(json.loads(process.stderr)["error"]["code"], code)

    def test_cli_known_fault_and_recompiled_parameter_change(self):
        self.assertEqual(self.call().returncode, 0)
        value = json.loads(self.out.read_text())
        self.assertEqual(value["raw"], [True, True])
        self.assertEqual(
            value["summary"],
            {
                "status": "fault",
                "reason": None,
                "activeSeconds": 60.0,
                "coveredSeconds": 60.0,
                "faultSeconds": 60.0,
            },
        )
        self.overrides.write_text(
            '{"smoothingSeconds":0,"confirmationSeconds":0,"pressureError":100}'
        )
        self.assertEqual(self.call().returncode, 0)
        value = json.loads(self.out.read_text())
        self.assertEqual(value["raw"], [False, False])
        self.assertEqual(value["summary"]["status"], "pass")

    def test_unknown_parameter(self):
        self.overrides.write_text('{"typo":1}')
        self.error(self.call(), "unknown_parameter")

    def test_bounds_and_numeric_shape(self):
        for value, code in [
            ("-1", "parameter_out_of_bounds"),
            ("true", "invalid_parameter"),
            ('"1"', "invalid_parameter"),
            ("NaN", "invalid_json"),
            (str(10**400), "invalid_parameter"),
            (str(-(10**400)), "invalid_parameter"),
        ]:
            with self.subTest(value=value):
                self.overrides.write_text('{"pressureError":' + value + "}")
                self.error(self.call(), code)

    def test_override_container_shape(self):
        self.overrides.write_text("[]")
        self.error(self.call(), "invalid_shape")

    def test_unknown_rule_and_arguments(self):
        self.error(self.call(["--rule", "absent"]), "not_implemented")
        self.error(self.call(["--typo"]), "invalid_arguments")

    def test_required_and_duplicate_columns(self):
        self.input.write_text(FC1_HEADER.replace("discharge_air_static_pressure,", "") + FC1_ROWS)
        self.error(self.call(), "missing_column")
        self.input.write_text(
            FC1_HEADER.replace("timestamp_utc,", "timestamp_utc,timestamp_utc,") + FC1_ROWS
        )
        self.error(self.call(), "invalid_shape")

    def test_row_shape_and_unknown_columns(self):
        self.input.write_text(FC1_HEADER + FC1_ROWS.replace(",200,250,", ",250,"))
        self.error(self.call(), "invalid_shape")
        self.input.write_text(
            FC1_HEADER.replace("timestamp_utc,", "timestamp_utc,typo,") + FC1_ROWS
        )
        self.error(self.call(), "unknown_column")

    def test_duplicate_decreasing_naive_and_invalid_timestamps(self):
        for stamp in [
            "2026-01-01T00:00:00Z",
            "2025-01-01T00:00:00Z",
            "2026-01-01T00:01:00",
            "not-a-date",
            "2026-01-01T01:01:00+01:00",
        ]:
            with self.subTest(stamp=stamp):
                self.input.write_text(FC1_HEADER + FC1_ROWS.replace("2026-01-01T00:01:00Z", stamp))
                self.error(self.call(), "invalid_timestamp")

    def test_nonfinite_sensor_is_unknown_not_a_false_healthy_sample(self):
        self.input.write_text(FC1_HEADER + FC1_ROWS.replace(",200,", ",NaN,"))
        self.assertEqual(self.call().returncode, 0)
        value = json.loads(self.out.read_text())
        self.assertEqual(value["raw"], [None, None])
        self.assertEqual(value["summary"]["reason"], "no_coverage")

    def test_empty_observations_keep_no_data_summary(self):
        self.input.write_text(FC1_HEADER)
        self.assertEqual(self.call().returncode, 0)
        value = json.loads(self.out.read_text())
        self.assertEqual(value["raw"], [])
        self.assertEqual(value["summary"]["reason"], "no_data")

    def test_failed_runtime_cannot_reuse_stale_success_artifact(self):
        self.assertEqual(self.call().returncode, 0)
        binary = self.here / "broken-runtime"
        binary.write_text("#!/bin/sh\nexit 1\n")
        binary.chmod(0o700)
        self.error(self.call(binary=binary), "runtime_failure")

    def test_handwritten_candidate_case_set_is_complete(self):
        process = self.call(["--candidate-handwritten"], command="conformance")
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        value = json.loads(self.out.read_text())
        expected = {
            (read_json(path)["id"], read_json(case)["id"])
            for path in (ROOT / "rules").rglob("card.yaml")
            if read_json(path)["id"] in cards(ROOT)
            for case in path.parent.glob("vectors/*/case.json")
        }
        self.assertEqual({(row["ruleId"], row["caseId"]) for row in value["results"]}, expected)
        self.assertTrue(all(row["pass"] for row in value["results"]))
        self.assertEqual(value["corpusDigest"], digest(ROOT))
        self.assertEqual(value["language"], "cdl")

    def capability_fixture(self, status):
        root = self.here / "catalog"
        folder = root / "rules/test/claimed"
        vector = folder / "vectors/one"
        vector.mkdir(parents=True)
        card = cards(ROOT)["g36.mzvav.fc01"]
        card["id"] = "test.claimed"
        card["implementations"]["cdl"]["status"] = status
        (folder / "card.yaml").write_text(json.dumps(card))
        (vector / "case.json").write_text(
            '{"id":"one","params":{"smoothingSeconds":0,"confirmationSeconds":0}}'
        )
        (vector / "input.csv").write_text(FC1_HEADER + FC1_ROWS)
        (vector / "expected.json").write_text(
            '{"raw":[true,true],"confirmed":[true,true],"summary":{"status":"fault","reason":null,"activeSeconds":60,"coveredSeconds":60,"faultSeconds":60}}'
        )
        (root / "conformance").mkdir()
        for helper in ["provenance.py", "results.schema.json"]:
            shutil.copy2(ROOT / "conformance" / helper, root / "conformance" / helper)
        shutil.copytree(
            PACKAGE,
            root / "packages/cdl",
            ignore=shutil.ignore_patterns("target", "build", "__pycache__", "*.log"),
        )
        return root

    def test_claimed_unknown_capability_is_red_and_cannot_be_filtered(self):
        root = self.capability_fixture("implemented")
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "packages.cdl.runner",
                "--root",
                str(root),
                "--artifacts",
                str(self.here / "artifacts"),
                "conformance",
                "--out",
                str(self.out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        rows = json.loads(self.out.read_text())["results"]
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["pass"])
        self.assertIn("not_implemented", rows[0]["differences"][0])

    def test_registered_not_implemented_is_skipped_without_candidate_override(self):
        root = self.capability_fixture("not_implemented")
        path = root / "rules/test/claimed/card.yaml"
        card = json.loads(path.read_text())
        card["id"] = "g36.mzvav.fc01"
        path.write_text(json.dumps(card))
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "packages.cdl.runner",
                "--root",
                str(root),
                "--artifacts",
                str(self.here / "artifacts"),
                "conformance",
                "--out",
                str(self.out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertEqual(json.loads(self.out.read_text())["results"], [])

    def test_different_runtime_source_cannot_receive_a_fresh_report(self):
        root = self.capability_fixture("implemented")
        (root / "packages/cdl/src/main.rs").write_text("different unexecuted code")
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "packages.cdl.runner",
                "--root",
                str(root),
                "--artifacts",
                str(self.here / "artifacts"),
                "conformance",
                "--out",
                str(self.out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.error(process, "invalid_root_runtime")
        self.assertFalse(self.out.exists())

    def test_conformance_cannot_use_an_arbitrary_prebuilt_binary(self):
        self.error(
            self.call(command="conformance", binary=PACKAGE / "target/debug/oba-cdl"),
            "unverifiable_runtime",
        )

    def test_legitimate_not_implemented_gap_is_empty_not_green_or_failing(self):
        root = self.capability_fixture("not_implemented")
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "packages.cdl.runner",
                "--root",
                str(root),
                "--artifacts",
                str(self.here / "artifacts"),
                "conformance",
                "--out",
                str(self.out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertEqual(json.loads(self.out.read_text())["results"], [])

    def test_ring_near_millisecond_boundary_is_refused_not_rounded(self):
        header = "timestamp_utc,operating_state,supply_fan_operating_status,zone_group_mode_last_changed_at\n"
        for stamp, elapsed in [
            ("2026-01-01T00:01:00.000000238Z", 60 + 2**-22),
            ("2026-01-01T00:00:59.999999762Z", 60 - 2**-22),
        ]:
            with self.subTest(stamp=stamp):
                self.input.write_text(header + "2026-01-01T00:00:00Z,1,1,0\n" + stamp + ",2,1,0\n")
                self.overrides.write_text('{"windowSeconds":60,"confirmationSeconds":0}')
                frame = csv_frames(self.input, cards(ROOT)["g36.mzvav.fc04"])
                self.assertEqual(frame[1]["timestamp"] - frame[0]["timestamp"], elapsed)
                process = self.call(["--rule", "g36.mzvav.fc04"])
                self.error(process, "unsupported_profile")
                self.assertIn("no tolerance", json.loads(process.stderr)["error"]["message"])

    def test_timestamp_fraction_not_silently_truncated_to_microseconds(self):
        self.input.write_text(FC1_HEADER + FC1_ROWS.replace("00:01:00Z", "00:01:00.000000238Z"))
        frame = csv_frames(self.input, cards(ROOT)["g36.mzvav.fc01"])
        self.assertEqual(frame[1]["timestamp"] - frame[0]["timestamp"], 60 + 2**-22)


if __name__ == "__main__":
    unittest.main()
