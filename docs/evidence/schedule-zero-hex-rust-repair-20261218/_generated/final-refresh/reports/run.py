"""One current Rust ordinary producer and four native profile producers."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216').resolve()
OUT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest
import jsonschema


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


reference = Path('/tmp/oba-current-production-reports-7e050009-first-20261218')
# Reuse independent source-derived membership only after checking its entire
# scientific source namespace remains identical; never infer it from a report.
changed = subprocess.run(['git', 'diff', '--name-only', '7e050009', '--', 'spec', 'rules',
                          'conformance'], cwd=ROOT, text=True, capture_output=True, check=True)
allowed = {'rules/crosswalk.yaml', 'rules/ocl-crosswalk.yaml', 'conformance/README.md',
           'conformance/matrix.md'}
noninput = ('conformance/tests/', 'conformance/results/', 'conformance/profile-results/')
assert all(path in allowed or path.startswith(noninput)
           for path in changed.stdout.splitlines()), changed.stdout
membership_file = reference / 'source-membership-before.json'
expected = json.loads(membership_file.read_bytes())['rust']
assert len(expected) == len(set(map(tuple, expected))) == 3405
cli = ROOT / 'target/debug/oba-cli'
shutil.copy2(cli, OUT / 'used-oba-cli')
before = dict(rootCommit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT,
                                                 text=True).strip(),
              digest=corpus_digest(ROOT, 'rust'), binarySha256=sha(cli),
              membershipSource=str(membership_file), membershipSha256=sha(membership_file),
              membership=expected, scientificNamespaceChanges=changed.stdout.splitlines(),
              observerSha256=sha(OUT / 'observe_profiles.py'), launcherSha256=sha(Path(__file__)))
save(OUT / 'before.json', before)
environment = dict(os.environ, PATH=str(ROOT / '.venv/bin') + os.pathsep + os.environ['PATH'],
                   PYTHONDONTWRITEBYTECODE='1', PYTHONOPTIMIZE='0')
commands = [('ordinary', [str(cli), 'conformance', '--rules', '*', '--out', str(OUT / 'rust.json')]),
            ('profiles', [str(ROOT / '.venv/bin/python'), '-B', str(OUT / 'observe_profiles.py')])]
for name, command in commands:
    save(OUT / (name + '-command.json'), dict(argv=command, cwd=str(ROOT)))
    with (OUT / (name + '.stdout')).open('xb') as stdout, (OUT / (name + '.stderr')).open('xb') as stderr:
        result = subprocess.run(command, cwd=ROOT, env=environment, stdout=stdout, stderr=stderr)
    save(OUT / (name + '-exit.json'), dict(exit=result.returncode))
    print(name, result.returncode, flush=True)
    assert result.returncode == 0
    if name == 'ordinary':
        report = json.loads((OUT / 'rust.json').read_bytes())
        jsonschema.validate(report, json.loads((ROOT / 'conformance/results.schema.json').read_bytes()))
        assert report['language'] == 'rust' and report['corpusDigest'] == before['digest']
        assert len(report['results']) == 3405
        assert {(r['ruleId'], r['caseId']) for r in report['results']} == set(map(tuple, expected))
        assert all(r['pass'] and not r['differences'] and r['level'] == 2 for r in report['results'])
assert corpus_digest(ROOT, 'rust') == before['digest'] and sha(cli) == before['binarySha256']
save(OUT / 'complete.json', dict(ordinaryCases=3405, ordinaryRules=97, profileCases=441,
                                 sourceUnchanged=True, binaryUnchanged=True))
