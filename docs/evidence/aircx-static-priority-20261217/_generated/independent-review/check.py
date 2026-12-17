"""Read-only saved source/control/result custody; no evaluator or test imports."""
from pathlib import Path
import json,hashlib,subprocess
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');P=R/'docs/evidence/aircx-static-priority-20261217';O=Path(__file__).parent
BASE='92c84469';HEAD='7814a687c18e07244e8c47b85aa32adbd8bd38b7'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.run(['git',*args],cwd=R,check=True,capture_output=True).stdout
def load(p):return json.loads(p.read_bytes())
index=load(P/'controls.json');assert len(index['cases'])==14 and len({x['id'] for x in index['cases']})==14
for path,key in [(index['authority'],'authoritySha256'),(index['base'],'baseSha256')]:assert sha((R/path).read_bytes())==index[key]
controls=[];counts={};saved=[]
for ref in index['cases']:
 path=P/ref['path'];body=path.read_bytes();assert sha(body)==ref['sha256'];assert git('show',BASE+':'+path.relative_to(R).as_posix())==body
 case=json.loads(body);assert case['request']['frame'] is None and set(case['expected'])=={'error'} and set(case['expected']['error'])=={'code','path'}
 controls.append({'id':ref['id'],'sha256':sha(body),'expected':case['expected']})
for phase in ['first','corrected']:
 for language in ['python','rust']:
  root=Path('/tmp/oba-aircx-static-'+phase+'-20261217')/language;assert {p.stem for p in root.glob('*.json')}=={x['id'] for x in controls};good=0
  for c in controls:
   path=root/(c['id']+'.json');actual=load(path);ok=actual==c['expected'];good+=ok;saved.append({'phase':phase,'language':language,'id':c['id'],'pass':ok,'actualSha256':sha(path.read_bytes())})
  counts[phase+'/'+language]={'pass':good,'fail':14-good}
assert counts=={'first/python':{'pass':7,'fail':7},'first/rust':{'pass':6,'fail':8},'corrected/python':{'pass':14,'fail':0},'corrected/rust':{'pass':14,'fail':0}}
reports=[]
for language in ['python','rust']:
 path=Path('/tmp/oba-aircx-static-regression-20261217')/(language+'.json');report=load(path);assert report['language']==language;rows=report['results'];assert len(rows)==454 and len({(x['ruleId'],x['caseId']) for x in rows})==454 and all(x['pass'] is True and x['differences']==[] for x in rows)
 reports.append({'language':language,'caseCount':454,'sha256':sha(path.read_bytes()),'scope':'Saved full regression report; not independent execution'})
files=['packages/python/src/open_building_analytics/aircx/_binding.py','packages/rust/crates/oba-rules/src/aircx/native/boundary.rs','packages/rust/crates/oba-rules/src/aircx/mod.rs','packages/python/tests/test_aircx_static_priority.py','packages/rust/crates/oba-rules/src/aircx/static_priority_controls.rs']
sources=[]
for name in files:
 body=(R/name).read_bytes();assert git('show',HEAD+':'+name)==body;sources.append({'path':name,'sha256':sha(body)})
changed=git('diff','--name-only',BASE,HEAD).decode().splitlines();assert set(changed)==set(files)
receipt={'reviewHead':HEAD,'base':BASE,'sourceFiles':sources,'frozen14':controls,'firstCorrectedCounts':counts,'savedResults':saved,'savedRegressionReports':reports,'unchangedExpectedOrMathFiles':True,'noNativeOrTestOrOracleExecution':True,'noSourceWrites':True,'limit':'Exact14airside administrative corners only; not arbitrary malformed-input parity'}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'counts':counts,'savedRegression':reports}))
