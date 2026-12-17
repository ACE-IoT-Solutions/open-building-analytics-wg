from pathlib import Path
import hashlib,json,sys
ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');PROOF=Path('/tmp/oba-chw-normal66-first-20261217');OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT))
from conformance import chilled_water as c
from conformance.profiles import validate_report
from conformance.profile_matrix import profile_cells
from scripts.minimum_oa.validate import validator

def exact(a,b):
 if type(a)!=type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(exact(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b,strict=True))
 return a==b
success_schema=validator("chw-low-delta/v1/response.schema.json",ROOT)
error_schema=validator("chw-low-delta/v1/diagnostic.schema.json",ROOT)

def sha(b):return hashlib.sha256(b).hexdigest()
before=json.loads((PROOF/'before.json').read_bytes());after=json.loads((PROOF/'after.json').read_bytes());assert before['source']==after['source'] and before['head']==after['head'];assert len(before['source'])==963
for name,expected in before['source'].items():assert sha((ROOT/name).read_bytes())==expected,name
manifest,reference=c.membership(ROOT);wanted={(x['ruleId'],x['caseId']):x for x in manifest['cases']};assert len(wanted)==66
reports=[]
for lang in ['python','rust']:
 report=json.loads((PROOF/(lang+'.json')).read_bytes());diagnostics=json.loads((PROOF/(lang+'-diagnostics.json')).read_bytes());assert validate_report(report,ROOT);assert len(report['results'])==66 and len(diagnostics)==66;assert {(x['ruleId'],x['caseId']) for x in report['results']}==set(wanted);assert all(x['pass'] and not x['differences'] and x['level']==1 for x in report['results']);assert {(x['ruleId'],x['caseId']) for x in diagnostics}==set(wanted)
 for d in diagnostics:
  key=(d['ruleId'],d['caseId']);expected=json.loads((ROOT/wanted[key]['expected']['path']).read_bytes());actual=d['response'];assert exact(actual,expected),key;(error_schema if 'error' in actual else success_schema).validate(actual)
  if lang=='rust':assert json.loads(d['stdout'])==actual and d['stderr']=='' and d['exitCode']==int('error' in actual)
 report['_path']=lang+'-chw1-profile.json';reports.append(report)
cells=profile_cells(ROOT,json.loads((ROOT/c.CARD).read_bytes()),reports)[c.PROFILE]['languages'];assert cells['python']['status']==cells['rust']['status']=='verified';assert cells['python']['casesPassed']==cells['rust']['casesPassed']==66;assert all(cells[x]['status']=='not implemented' for x in ['sql','r','axon','cdl'])
assert sha((PROOF/'used-oba-cli').read_bytes())==before['usedCliSha256']==after['usedCliSha256']
receipt={'reportSource':before['head'],'currentRootSourceFilesVerified':963,'sourceDrift':0,'fullDiagnosticsReviewed':132,'actualResponseSchemas':132,'reportMembershipAndFreshDigest':'PASS each66 Level1','profileCells':'Python/Rust verified66; other4 unavailable','usedCliSha256':before['usedCliSha256'],'noEvaluatorRerun':True}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
