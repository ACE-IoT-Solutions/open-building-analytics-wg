"""Stdlib saved-only report membership and whole APAR body audit."""
import hashlib,json,struct
from pathlib import Path
B=Path(__file__).parent;R=B/'root-source';A=Path('/tmp/oba-apar-sql-first-20261217/authority');count=0
load=lambda b:json.loads(b,parse_int=float,parse_float=float)
def same(a,b):
 global count
 assert type(a)is type(b),(type(a),type(b))
 if type(b)is float:assert struct.pack('>d',a)==struct.pack('>d',b),(a,b);count+=1
 elif type(b)is dict:
  assert set(a)==set(b)
  for k in b:same(a[k],b[k])
 elif type(b)is list:
  assert len(a)==len(b)
  for x,y in zip(a,b,strict=True):same(x,y)
 else:assert a==b
cases=json.loads((A/'docs/evidence/apar-sql-native-20261217/_generated/cases351.json').read_bytes());keys={(r['ruleId'],r['caseId']) for r in cases};assert len(cases)==len(keys)==351
index={(r['ruleId'],r['caseId']):r for r in cases}
for r in cases:
 for k in ('case','input','expected'):assert (R/r[k]).read_bytes()==(A/r[k]).read_bytes()
refs=[]
for n in ('python-frozen351.json','rust-frozen351.json'):
 raw=(A/'docs/evidence/apar-r-native-20261216/_generated'/n).read_bytes();v=load(raw);v=v['results'] if type(v)is dict else v;d={(r['ruleId'],r['caseId']):r['output'] for r in v};assert len(d)==351 and set(d)==keys;refs.append(d)
results=[]
for engine in ('postgres','duckdb'):
 report=json.loads((B/(engine+'-ordinary-first.json')).read_bytes());actual={(r['ruleId'],r['caseId']) for r in report['results']};assert len(actual)==len(report['results']) and all(r['pass'] and r['level']==2 and r['differences']==[] for r in report['results'])
 expected=set()
 for p in (R/'rules').rglob('card.yaml'):
  c=json.loads(p.read_bytes())
  if c['implementations']['sql']['status']=='not_implemented':continue
  if engine=='duckdb' and ('profile'in c['pipeline'] or 'sourceScreening'in c['pipeline']):continue
  for case in (p.parent/'vectors').glob('*/case.json'):expected.add((c['id'],json.loads(case.read_bytes())['id']))
 assert actual==expected,(engine,len(actual),len(expected))
 lines=[json.loads(x) for x in (B/(engine+'-ordinary-first.json.apar-first.jsonl')).read_bytes().splitlines()];header=lines.pop(0);assert 'installedArtifact'in header
 assert len(lines)==351 and {(x['ruleId'],x['caseId']) for x in lines}==keys
 for line in lines:
  key=(line['ruleId'],line['caseId']);r=index[key];assert line['exit']==0
  argv=line['argv'];assert argv[argv.index('--rule')+1]==r['ruleId'];assert argv[argv.index('--profile')+1]=='oba-apar-'+engine+'-v1';assert Path(argv[argv.index('--input')+1]).read_bytes()==(A/r['input']).read_bytes()
  body=load(bytes.fromhex(line['stdoutHex']));assert set(body)=={'raw','confirmed','diagnostics','timeline','summary'}
  e=load((A/r['expected']).read_bytes());same({k:body[k] for k in e},e)
  for ref in refs:same(body,ref[key])
 results.append(dict(engine=engine,cases=len(actual),nativeIDs=len({r[0] for r in actual}),aparBodies=351,corpusDigest=report['corpusDigest']))
with (B/'saved-verification-first.json').open('x') as f:json.dump(dict(passed=True,results=results,numericComparisons=count,candidateCalls=False,scope='Fresh normal metadata/membership; APAR independent three-field comparison and separate full-five historical regressions. Other families rely on unchanged actual ordinary comparator, not this stronger APAR body audit.'),f,indent=2)
print('SAVED PASS',results,'numeric',count)
