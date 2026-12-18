from pathlib import Path
import hashlib
import json
import os
import subprocess

OUT = Path(__file__).parent
before = json.loads((OUT / 'launch-before.json').read_text())
for record in before['files']:
    path = OUT / record['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == record['sha256'], path
source = json.loads((OUT / 'source-inputs.json').read_text())
root = Path(before['cwd'])
for record in source['files']:
    path = root / record['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == record['sha256'], path
assert not Path(before['environmentOverrides']['CARGO_TARGET_DIR']).exists()
first = OUT / 'first'
first.mkdir()
environment = os.environ.copy()
environment.update(before['environmentOverrides'])
with (first / 'stdout').open('xb') as stdout, (first / 'stderr').open('xb') as stderr:
    process = subprocess.Popen(before['argv'], cwd=root, env=environment,
                               stdout=stdout, stderr=stderr)
    (first / 'process.json').write_text(json.dumps(dict(pid=process.pid, argv=before['argv']), indent=2)+'\n')
    print(json.dumps(dict(pid=process.pid, output=str(first))), flush=True)
    code = process.wait()
(first / 'exit.json').write_text(json.dumps(dict(exitCode=code), indent=2)+'\n')
print(json.dumps(dict(exitCode=code)), flush=True)
raise SystemExit(code)
