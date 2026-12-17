"""Independent saved evidence audit; no scientific evaluator or artifact execution."""
from pathlib import Path
import hashlib
import json
import sys
import tarfile

ROOT = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
PROOF = Path('/tmp/oba-chw-joint-v2-sdk-20261217')
SAVED = Path('/tmp/oba-oa1-contract-draft-20261216/docs/evidence/chw1-joint-v2-installed-sdk-20261217/_generated')
OUT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from conformance import chilled_water as c
from conformance.profiles import validate_report
from scripts.minimum_oa.validate import validator

def sha(body): return hashlib.sha256(body).hexdigest()
def exact(a,b):
    if type(a) is not type(b): return False
    if isinstance(a,dict): return a.keys()==b.keys() and all(exact(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b,strict=True))
    return a==b

archive=SAVED/'proof.tar.gz'
assert sha(archive.read_bytes())=='c30eddc0382d926527c306ad5450a6ed5f8f38050258f7f30de6cfa385e66b54'
ledger=json.loads((SAVED/'portable-members.json').read_bytes())
expanded=0
with tarfile.open(archive,'r:gz') as t:
    members=t.getmembers()
    assert len(members)==len(ledger)==9670
    assert {m.name for m in members}==set(ledger)
    for m in members:
        assert m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts
        body=t.extractfile(m).read();expected=ledger[m.name]
        assert len(body)==m.size==expected['bytes'] and sha(body)==expected['sha256'],m.name
        expanded+=len(body)
assert expanded==169684301
before=json.loads((PROOF/'normal-before.json').read_bytes())
after=json.loads((PROOF/'normal-after.json').read_bytes())
assert before['source']==after['source'] and before['digests']==after['digests']
assert before['usedCliSha256']==after['usedCliSha256']
for name,expected in before['source'].items(): assert sha((ROOT/name).read_bytes())==expected,name
assert 'site-packages/open_building_analytics/chilled_water/__init__.py' in before['installedNative']
assert Path(before['installedNative']).resolve().is_relative_to(PROOF.resolve())
manifest,reference=c.membership(ROOT)
wanted={(row['ruleId'],row['caseId']):row for row in manifest['cases']}
assert len(wanted)==66
schemas={False:validator('chw-low-delta/v1/response.schema.json',ROOT),True:validator('chw-low-delta/v1/diagnostic.schema.json',ROOT)}
for language in ['python','rust']:
    report=json.loads((PROOF/(language+'.json')).read_bytes())
    actuals=json.loads((PROOF/(language+'-diagnostics.json')).read_bytes())
    assert validate_report(report,ROOT)
    assert report['corpusDigest']==before['digests'][language]==c.profile_digest(ROOT,language)
    assert len(report['results'])==len(actuals)==66
    assert {(x['ruleId'],x['caseId']) for x in report['results']}==set(wanted)
    assert all(x['pass'] and not x['differences'] and x['level']==1 for x in report['results'])
    assert {(x['ruleId'],x['caseId']) for x in actuals}==set(wanted)
    for row in actuals:
        key=(row['ruleId'],row['caseId']);actual=row['response']
        expected=json.loads((ROOT/wanted[key]['expected']['path']).read_bytes())
        assert exact(actual,expected),key
        schemas['error' in actual].validate(actual)
        if language=='rust':
            assert json.loads(row['stdout'])==actual and row['stderr']==''
            assert row['exitCode']==int('error' in actual)
receipt={'decision':'SAVED_ARCHIVE_AND_CURRENT_REPORTS_CLEAR','archiveMembers':9670,'expandedBytes':expanded,
         'sourceFilesVerifiedCurrent':len(before['source']),'fullResponsesReviewed':132,'schemasValidated':132,
         'pythonDigest':before['digests']['python'],'rustDigest':before['digests']['rust'],
         'scope':'Saved artifact/report audit; no new native/SDK/oracle execution.',
         'installedPythonModule':before['installedNative'],'usedCliSha256':before['usedCliSha256']}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
