"""Frozen one owned PG17.12 source insertion/scalar epoch. No evaluator/renderer/FDD calls."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

SOURCE = Path(__file__).parent
OUTPUT = Path("/tmp/oba-schedule-source-boundary-corrected1-20261218")
PG = Path("/opt/homebrew/opt/postgresql@17/bin")
MANIFEST = SOURCE / "SOURCE-RUNTIME-PINS.json"
PYTHON = "/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python3.13"
SOCKET_PORT = "55468"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def launch():
    manifest_raw = MANIFEST.read_bytes()
    inputs = json.loads(manifest_raw)
    for row in inputs["inputs"]:
        if sha(Path(row["path"])) != row["sha256"]:
            raise RuntimeError("Frozen source/runtime input differs: " + row["path"])
    if shutil.disk_usage(OUTPUT.parent).free < 5 * 1024**3:
        raise RuntimeError("Owned source probe requires5GiB free before cluster creation")
    OUTPUT.mkdir()
    (OUTPUT / "source-runtime-manifest-before.json").write_bytes(manifest_raw)
    socket = OUTPUT / "socket"
    socket.mkdir(mode=0o700)
    data = OUTPUT / "db"
    commands = []

    def run(label, argv):
        start = time.time()
        with (OUTPUT / (label + ".stdout")).open("xb") as out, (OUTPUT / (label + ".stderr")).open("xb") as err:
            completed = subprocess.run(argv, stdout=out, stderr=err)
        commands.append({"label": label, "argv": argv, "exit": completed.returncode,
                         "start": start, "end": time.time()})
        (OUTPUT / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        print(label, completed.returncode, flush=True)
        return completed.returncode

    started = False
    try:
        if run("initdb-first", [str(PG / "initdb"), "-D", str(data), "--username=oba_schedule_source",
                               "--encoding=UTF8", "--no-locale", "--auth-local=trust", "--auth-host=reject"]):
            raise RuntimeError("First owned initdb failed")
        options = f"-k {socket} -p {SOCKET_PORT} -c listen_addresses='' -c max_connections=10 -c shared_buffers=16MB"
        status = run("server-start-first", [str(PG / "pg_ctl"), "-D", str(data), "-l",
                                            str(OUTPUT / "server.log"), "-o", options, "-w", "start"])
        started = (data / "postmaster.pid").exists()
        if status:
            raise RuntimeError("First owned server start failed")
        dsn = f"host={socket} port={SOCKET_PORT} dbname=postgres user=oba_schedule_source"
        command = [PYTHON, str(SOURCE / "observe.py"), "--manifest", str(MANIFEST),
                   "--recipes", inputs["recipes"], "--parameters", inputs["parameters"],
                   "--helper", inputs["helper"], "--dsn", dsn, "--out", str(OUTPUT / "observations")]
        if run("source-observation-first", command):
            raise RuntimeError("First source insertion/scalar observation stopped; preserve no retry")
    finally:
        if started:
            status = run("owned-server-stop", [str(PG / "pg_ctl"), "-D", str(data), "-m", "fast", "-w", "stop"])
            if status:
                raise RuntimeError("Owned source server stop requires review")
        if MANIFEST.read_bytes() != manifest_raw:
            raise RuntimeError("Source runtime manifest drifted")
        post = [{"path": row["path"], "sha256": sha(Path(row["path"]))} for row in inputs["inputs"]]
        (OUTPUT / "inputs-after-launch.json").write_text(json.dumps(post, indent=2) + "\n")
        if any(row["sha256"] != before["sha256"] for row, before in zip(post, inputs["inputs"], strict=True)):
            raise RuntimeError("Source/runtime inputs drifted")


if __name__ == "__main__":
    launch()
