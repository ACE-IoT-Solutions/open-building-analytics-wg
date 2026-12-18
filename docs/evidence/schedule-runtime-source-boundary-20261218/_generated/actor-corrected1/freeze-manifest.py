"""Read/hash source/installed metadata only; no driver import, server, scalar or evaluator."""

import ast
import hashlib
from importlib import metadata
import json
from pathlib import Path
import sys

B = Path(__file__).resolve().parent
P = B.parent
R = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
PG = Path('/opt/homebrew/opt/postgresql@17/bin')
HELPER = R / 'docs/evidence/openfdd-remaining-source-intake-20261215/upstream/sql/fdd/postgres/postgres_helpers.sql'
PARAMETERS = R / 'docs/evidence/openfdd-schedule-runtime-source-contract-20261215/parameters/sched-1.json'
RECIPES = P / 'uncased-string-recipes/recipes.json'
PRIOR = Path('/tmp/oba-ascii-pg17-first-20261217/receipt.json')
commands = {
    'callStatus':'HOLD', 'command':[sys.executable,str(B/'launch.py')],
    'workingDirectory':str(R),
    'stdout':'/tmp/oba-schedule-source-boundary-launch-corrected1-20261218.stdout',
    'stderr':'/tmp/oba-schedule-source-boundary-launch-corrected1-20261218.stderr',
    'outputNamespace':'/tmp/oba-schedule-source-boundary-corrected1-20261218',
    'sourceNamespace':str(B), 'noSourceOutputOverlap':True,
    'ownership':'new cluster/socket only; own pg_ctl stop in finally; no existing DB/container/cache changes',
    'scope':'13 field-specific original TEXT insertion/scalar observations; zero detector SELECTs/candidate calls',
}
(B/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n')
prior = json.loads(PRIOR.read_bytes())
for name in ('postgres','initdb','pg_ctl'):
    assert hashlib.sha256((PG/name).read_bytes()).hexdigest() == prior['binaryPins'][name], name
inputs = {
    B/'observe.py', B/'launch.py', B/'freeze-manifest.py', B/'COMMANDS.json', RECIPES,
    HELPER, PARAMETERS, PRIOR, P/'freeze-string-recipes.py', P/'freeze-string-recipes-with-spans.py',
    P/'source-callsite-witnesses/observe-executed-v2.py',
    P/'source-callsite-witnesses/supplemental-final.py',
    P/'SOURCE-BOUNDARY-OBSERVATION-PLAN.md', P/'STRING-SOURCE-WITNESSES.md',
    R/'conformance/schedule_runtime_authority.json',
    R/'docs/evidence/openfdd-schedule-runtime-source-contract-20261215/pg17-qualification/first-pg-observations.tar.gz',
    R/'rules/openfdd/sched-1/vectors/occupancy-bad-numeric/request.json',
    R/'rules/openfdd/sched-1/vectors/occupancy-bad-numeric/expected.json',
    R/'rules/openfdd/sched-1/vectors/occupancy-bad-numeric/authority.json',
    Path(sys.executable).resolve(),
}
inputs.update((P/'uncased-string-recipes').glob('*.json'))
inputs.update(PG/name for name in ('postgres','initdb','pg_ctl'))
versions = {}
for name in ('psycopg','psycopg-binary'):
    distribution = metadata.distribution(name)
    versions[name] = distribution.version
    for member in distribution.files:
        path = Path(distribution.locate_file(member)).resolve()
        if path.is_file() and not ('__pycache__' in path.parts or path.suffix == '.pyc'):
            inputs.add(path)
rows = [{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
         'bytes':path.stat().st_size} for path in sorted(inputs)]
for name in ('observe.py','launch.py','freeze-manifest.py'):
    ast.parse((B/name).read_bytes(),filename=str(B/name))
receipt = {
    'status':'SOURCE ONLY; calls HOLD pending Root final review', 'inputs':rows,
    'recipes':str(RECIPES), 'parameters':str(PARAMETERS), 'helper':str(HELPER),
    'distributionMetadata':versions, 'python':sys.version, 'executable':sys.executable,
    'postgresExecutablePinsEqualPriorActual17_12Receipt':True,
    'runtimeRequirement':'Actual version()/server_version_num170012 required before helper/INSERT',
    'portabilityLimit':'Homebrew17.12 platform observation; external dynamically loaded PG/system libs not fully hash-pinned; no hermetic/cross-platform claim',
    'sourceActorRecipes':13, 'originalDetectorSELECTs':0, 'candidateCalls':0,
    'sourceBoundaryCalls':0, 'postgresExecutablesInvoked':0, 'syntaxOnly3FilesPass':True,
}
(B/'SOURCE-RUNTIME-PINS.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(len(rows),'source/runtime pins; exact prior17.12 executables; syntax only; no calls')
