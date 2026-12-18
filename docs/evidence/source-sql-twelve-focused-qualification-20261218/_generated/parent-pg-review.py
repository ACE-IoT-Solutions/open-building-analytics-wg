from pathlib import Path
import sys,json,hashlib,struct,math
work=Path('/tmp/oba-source-sql-twelve-focused-production-corrected1-20261218');root=work/'root-source';prefix=root/'conformance/results/sql-source12-postgres.json.source-first'
sys.path.insert(0,str(root))
def audit(event,args):
 if event=='import' and args[0].split('.')[0] in {'oba_source_sql','open_fdd','duckdb','psycopg','psycopg_binary'}:raise RuntimeError('Forbidden scientific/driver import in saved review: '+args[0])
sys.addaudithook(audit)
from packages.sql.harness import source_cases
from jsonschema import Draft202012Validator
report=json.loads((root/'conformance/results/sql-source12-postgres.json').read_bytes())
Draft202012Validator(json.loads((root/'conformance/results.schema.json').read_bytes())).validate(report)
assert report['engine']=='postgres' and report['language']=='sql' and report['corpusDigest']=='3be65191ee13f0a68250335d04541b089b021b9165474c39e72925e47aadb2dc'
assert len(report['results'])==950 and len({r['ruleId'] for r in report['results']})==12
assert all(r['level']==2 and r['pass'] is True and not r['differences'] and r['implementationVersion']=='0.1.0' and r['runtimeVersion']=='PostgreSQL 17.12' for r in report['results'])
records=[json.loads(x) for x in (prefix/'actual-bodies.jsonl').read_text().splitlines()];assert len(records)==950
rows={(r['ruleId'],r['caseId']):r for r in records};assert len(rows)==950
assert set(rows)=={(r['ruleId'],r['caseId']) for r in report['results']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(actual,want):
 if isinstance(want,dict):
  assert type(actual)is dict and actual.keys()==want.keys()
  for k,v in want.items():exact(actual[k],v)
 elif isinstance(want,list):
  assert type(actual)is list and len(actual)==len(want)
  for a,w in zip(actual,want,strict=True):exact(a,w)
 elif type(want) in (int,float):
  assert type(actual) in (int,float) and math.isfinite(float(actual)) and struct.pack('>d',float(actual))==struct.pack('>d',float(want))
 else:assert type(actual)is type(want) and actual==want
counts={};errors=0
for selected in sorted({r['ruleId'] for r in records}):
 card=json.loads((root/'rules/openfdd'/selected.removeprefix('openfdd.')/'card.yaml').read_bytes())
 cases=source_cases.cases(root,card);counts[selected]=len(cases)
 for case in cases:
  row=rows[selected,case['id']];folder=prefix/'cases'/selected/case['id']
  assert (folder/'request.json').read_bytes()==case['request'] and sha(folder/'request.json')==row['requestSha256']
  raw=(folder/'stdout').read_bytes();assert hashlib.sha256(raw).hexdigest()==row['stdoutSha256']
  actual=json.loads(raw);exact(actual,row['actual']);exact(actual,json.loads((folder/'actual.json').read_bytes()))
  assert json.loads((folder/'exit.json').read_bytes())=={'exit':0}
  command=json.loads((folder/'command.json').read_bytes());argv=command['command'] if type(command)is dict else command
  option='--request' if selected in source_cases.SCHEDULE else '--input'
  assert Path(argv[argv.index(option)+1]).is_absolute() and Path(argv[argv.index('--diagnostics-out')+1]).is_absolute()
  expected=case['expected']
  if selected.startswith('openfdd.econ-') and 'error' in expected:
   assert set(actual)=={'error'} and isinstance(actual['error'],dict)
   exact({k:actual['error'].get(k) for k in expected['error']},expected['error']);errors+=1
  else:exact(actual,expected);errors+=int('error' in expected)
  assert (folder/'stdout').stat().st_mtime_ns<=(folder/'actual.json').stat().st_mtime_ns
assert sum(counts.values())==950
receipt={'scope':'Independent saved-only PostgreSQL focused source12 review; not a current whole SQL report','rules':12,'cases':950,'completeRequestBytesAndRawStdoutBodiesVerified':True,'successComparison':'all nested keys/types and exact binary64 numbers','errorComparison':'complete saved actual envelope; every independently declared expected field, preserving original ECON code/state scope','errorCases':errors,'sourceCaseCounts':counts,'schemaValid':True,'relativePathRepairActualArgumentsAbsolute':True,'newScientificCalls':0,'ownedShutdownAndPostCustody':'checked separately at campaign terminal'}
Path('/tmp/oba-source-sql-focused-pg-parent-saved-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
