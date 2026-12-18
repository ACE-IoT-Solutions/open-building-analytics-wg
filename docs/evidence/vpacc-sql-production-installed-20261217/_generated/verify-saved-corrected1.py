"""Saved-only complete original VPACC73 ABI and current global report identities."""
import hashlib,json,struct
from pathlib import Path
B=Path(__file__).parent;R=B/'root-source';numeric=0;negativezero=0
load=lambda raw:json.loads(raw,parse_int=float,parse_float=float)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def same(a,e,path=''):
 global numeric,negativezero
 assert type(a)is type(e),(path,type(a),type(e))
 if type(e)is float:
  assert struct.pack('>d',a)==struct.pack('>d',e),(path,a,e);numeric+=1
  if struct.pack('>d',e).hex()=='8000000000000000':negativezero+=1
 elif type(e)is dict:
  assert set(a)==set(e),(path,set(a),set(e))
  for k in e:same(a[k],e[k],path+'/'+k)
 elif type(e)is list:
  assert len(a)==len(e),(path,len(a),len(e))
  for i,(x,y) in enumerate(zip(a,e,strict=True)):same(x,y,path+'/'+str(i))
 else:assert a==e,(path,a,e)
authority=R/'docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json';assert sha(authority.read_bytes())=='fe55d154a333cc38b9939e29203164180eaa11c35024e04413772c233ee122b1'
pins={r['path']:r for r in json.loads(authority.read_bytes())['files']}
def members(raw):
 text=raw.decode('utf-8');decoder=json.JSONDecoder();i=text.index('{')+1;result={}
 while True:
  while text[i].isspace():i+=1
  if text[i]=='}':return result
  key,i=decoder.raw_decode(text,i)
  while text[i].isspace():i+=1
  assert text[i]==':';i+=1
  while text[i].isspace():i+=1
  start=i;_,i=decoder.raw_decode(text,i);result[key]=text[start:i].encode('utf-8')
  while text[i].isspace():i+=1
  if text[i]=='}':return result
  assert text[i]==',';i+=1
def original(path):
 b=(R/path).read_bytes();p=pins[path];assert sha(b)==p['sha256'] and len(b)==p['bytes'];return b
ledger=json.loads(original('docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json'));assert len(ledger)==73 and len({r['sourceCase'] for r in ledger})==73
cases={}
for r in ledger:
 p=R/r['sourceCase'];case=json.loads(original(r['sourceCase']));rid='vpacc.'+p.parts[p.parts.index('vpacc')+1];k=(rid,case['id']);assert k not in cases
 e=(R/r['richExpected']).read_bytes();assert sha(e)==r['richExpectedSha256'];cases[k]=(r,case,load(e))
 original((p.parent/'input.csv').relative_to(R).as_posix())
 if 'typedInput'in case:original((p.parent/case['typedInput']['path']).relative_to(R).as_posix())
results=[]
for engine in ('duckdb','postgres'):
 path=R/'conformance/results'/('sql-'+engine+'.json');report=json.loads(path.read_bytes());seen={(r['ruleId'],r['caseId']) for r in report['results']};assert len(seen)==len(report['results'])
 assert all(r['pass']is True and r['level']==2 and r['differences']==[] for r in report['results'])
 expected=set()
 for p in (R/'rules').rglob('card.yaml'):
  c=json.loads(p.read_bytes());cap=c['implementations']['sql']
  if cap['status']=='not_implemented':continue
  if engine=='duckdb' and ('profile'in c['pipeline'] or 'sourceScreening'in c['pipeline']):continue
  for case in (p.parent/'vectors').glob('*/case.json'):expected.add((c['id'],json.loads(case.read_bytes())['id']))
 assert seen==expected,(engine,len(seen),len(expected),seen^expected)
 side=Path(str(path)+'.vpacc-first.jsonl');lines=[json.loads(x) for x in side.read_bytes().splitlines()];header=lines.pop(0);assert 'installedArtifact'in header
 assert len(lines)==73 and {(r['ruleId'],r['caseId']) for r in lines}==set(cases)
 successes=0;errors=0;routes={}
 for line in lines:
  key=(line['ruleId'],line['caseId']);r,case,e=cases[key];assert line['exit']in (0,2)
  command=line['argv'];assert command[command.index('--rule')+1]==key[0];assert command[command.index('--profile')+1]=='oba-vpacc-'+engine+'-v1'
  actual=load(bytes.fromhex(line['stdoutHex']));same(actual,e)
  if 'error'in e:errors+=1;assert line['exit']==2
  else:successes+=1;assert line['exit']==0 and set(actual)=={'policyId','raw','confirmed','summary','diagnostics'} and len(actual['diagnostics'])==17
  tr=line['transport'];routes[tr['kind']]=routes.get(tr['kind'],0)+1
  p=R/r['sourceCase'];rawmembers=members(p.read_bytes())
  if 'typedInput'in case:
   frame=(p.parent/case['typedInput']['path']).read_bytes();assert tr['originalSha256']==sha(frame);request=bytes.fromhex(tr['requestHex']);decoded=load(request);assert decoded['frame']==load(frame);expectedrequest=b'{"ruleId":'+json.dumps(key[0]).encode()+b',"frame":'+frame+b',"params":'+rawmembers.get('params',b'null')+b',"vpaccBinding":'+rawmembers['vpaccBinding']+b'}';assert request==expectedrequest
  else:
   csv=(p.parent/'input.csv').read_bytes();assert tr['originalSha256']==sha(csv);assert bytes.fromhex(tr['bindingHex'])==rawmembers['vpaccBinding'] and bytes.fromhex(tr['paramsHex'])==rawmembers.get('params',b'null')
 results.append(dict(engine=engine,nativeIDs=len({x[0] for x in seen}),cases=len(seen),vpaccBodies=73,richSuccesses=successes,ownedErrors=errors,routes=routes,corpusDigest=report['corpusDigest'],reportSha256=sha(path.read_bytes()),sidecarSha256=sha(side.read_bytes())))
with (B/'saved-verification-corrected1.json').open('x') as f:json.dump(dict(passed=True,results=results,numericComparisons=numeric,negativeZeroComparisons=negativezero,candidateCalls=False,scope='Current full ordinary membership/status, original independent VPACC73 complete rich bodies; existing other-family comparisons remain actual runner scope.'),f,indent=2)
print('SAVED PASS',results,'numeric',numeric,'negativezero',negativezero)
