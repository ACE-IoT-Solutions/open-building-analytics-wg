"""Check source pins and literal membership only; never import source/candidate modules."""
from pathlib import Path
import ast
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).parent
pins = json.loads((ROOT/'source-pins.json').read_bytes())
sha = lambda b: hashlib.sha256(b).hexdigest()
for path, info in pins['files'].items():
    raw = (ROOT/'upstream'/path).read_bytes()
    assert len(raw) == info['bytes'] and sha(raw) == info['sha256']
    assert raw == subprocess.check_output(['git','-C',pins['localGitCache'],'show',pins['gitCommit']+':'+path])
missing = json.loads((ROOT/'missing51.json').read_bytes())
registry = (ROOT/'upstream/sql/fdd/registry.yaml').read_text()
ids = re.findall(r'^- rule_id:\s*(\S+)\s*$',registry,re.M)
assert len(ids) == len(set(ids)) == 89
repository = '/tmp/oba-native-profiles-sql-portal-integration-20261216'
paths = subprocess.check_output(['git','-C',repository,'ls-tree','-r','--name-only',missing['rootReadHead'],'--','rules/openfdd'],text=True).splitlines()
represented = {}
for path in paths:
    if not path.endswith('/card.yaml'): continue
    raw = subprocess.check_output(['git','-C',repository,'show',missing['rootReadHead']+':'+path])
    card = json.loads(raw)
    source_id = 'FC13-SAT-HIGH' if card['id'] == 'openfdd.fc13' else card['id'].split('.',1)[1].upper()
    assert source_id in ids
    represented[card['id']] = source_id
assert len(represented) == 38 and represented == missing['represented']
assert sorted(set(ids)-set(represented.values())) == missing['missing']
assert missing['missingCount'] == len(missing['missing']) == 51
body = json.loads((ROOT/'hand28.json').read_bytes())
assert body['sourceCommit'] == pins['gitCommit']
assert len(body['records']) == len({r['id'] for r in body['records']}) == 28
rules = {'SV-RANGE','SV-FLATLINE','SV-SPIKE','SV-STALE'}
kinds = {'healthy','fault','boundary','missing','gap','gate_off','irregular'}
tuning = {r['rule_id']:r for r in json.loads((ROOT/'upstream/sql/fdd/tuning_catalog.json').read_bytes())['rules']}
for rule in rules:
    rows = [r for r in body['records'] if r['sourceRuleId'] == rule]
    assert len(rows) == 7 and {r['kind'] for r in rows} == kinds
    for row in rows:
        n = len(row['clock']['elapsedSeconds'])
        assert n == len(row['values']) == len(row['resolvedProof'])
        owned = row['expectedOwnedScience']
        assert n == len(owned['pandasPublishedRaw']) == len(owned['pandasPublishedConfirmed'])
        assert all(type(v) is bool for v in owned['pandasPublishedRaw'])
        assert owned['pandasFaultSampleCount'] == sum(owned['pandasPublishedConfirmed'])
        assert owned['pandasStatus'] == ('FAULT' if owned['pandasFaultSampleCount'] else 'PASS')
        params = row['parametersByPolicy']['sqlAcceptedTuners']
        assert params.keys() <= tuning[rule]['parameters'].keys()
        for key,value in params.items():
            definition = tuning[rule]['parameters'][key]
            assert definition['min'] <= value <= definition['max']
# Registration ASTs are inspected as inert source, not imported or executed.
source = ast.parse((ROOT/'upstream/open_fdd/rules/cookbook_catalog.py').read_bytes())
registered = {}
for node in ast.walk(source):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == 'CookbookRule' and node.args and isinstance(node.args[0],ast.Constant) and node.args[0].value in rules:
        assert isinstance(node.args[6],ast.Name)
        registered[node.args[0].value] = node.args[6].id
assert registered == {'SV-RANGE':'_sweep_range','SV-FLATLINE':'_sweep_flatline','SV-SPIKE':'_sweep_spike','SV-STALE':'_sweep_stale'}
# Preserve the separate framing check as an ordinary stdlib-only data check.
result = subprocess.run(['python3',str(ROOT/'verify_framing.py')],capture_output=True,text=True)
assert result.returncode == 0, result.stderr
out = dict(scope='Source/Git/JSON/AST and literal framing only; zero evaluator/oracle/native/backend/build calls',sourceCommit=pins['gitCommit'],rootInventoryHead=missing['rootReadHead'],sourceFiles=len(pins['files']),registry89=True,actualOpenfdd38=True,missing51=missing['missing'],selectedRules=sorted(rules),actualPandasRegistrations=registered,handCases=28,kindsPerRule=7,fullEnvelopes=False,handScienceValidatedByNativeOrOracle=False,originalExpectedFieldsUnchangedByFramingRepair=True,handSha256=sha((ROOT/'hand28.json').read_bytes()),limits='No source/hand independent peer yet; full public contracts/adapters/domain controls and Root GO required before future calls')
(ROOT/'receipt.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='missing51'},indent=2))
