from pathlib import Path
import hashlib,json,math,struct
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
stage=Path('/tmp/oba-vpacc-sql-production-first-20261217').resolve()
out=Path('/tmp/oba-vpacc-production-parent-review-corrected1-20261217');out.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
authority=json.loads((root/'docs/evidence/vpacc-sql-native-20261217/_generated/authority-before.json').read_bytes())
pins={r['path']:r['sha256'] for r in authority['files']}
ledger_path='docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json'
assert sha((root/ledger_path).read_bytes())==pins[ledger_path]
ledger=json.loads((root/ledger_path).read_bytes());assert len(ledger)==73
cases={};checked=set()
for r in ledger:
 c=json.loads((root/r['sourceCase']).read_bytes());key=('vpacc.'+r['case'].split('/')[0],c['id']);assert key not in cases
 paths=[r[k] for k in ['sourceCase','sourceInput','richExpected','handRecord']]
 if 'typedInput' in c:paths.append(str(Path(r['sourceCase']).parent/c['typedInput']['path']))
 for rel in paths:
  assert sha((root/rel).read_bytes())==pins[rel],rel;checked.add(rel)
 assert sha((root/r['richExpected']).read_bytes())==r['richExpectedSha256']
 cases[key]=(r,c)
def unique(pairs):
 result={}
 for k,v in pairs:
  assert k not in result,k
  result[k]=v
 return result
def finite(s):
 value=float(s);assert math.isfinite(value),s;return value
def strict(raw):
 return json.loads(raw,object_pairs_hook=unique,parse_float=finite,parse_int=finite,parse_constant=lambda s:(_ for _ in ()).throw(AssertionError(s)))
def compare(a,b):
 if isinstance(b,float):
  assert type(a) is float and struct.pack('>d',a)==struct.pack('>d',b)
  return 1
 assert type(a) is type(b),(type(a),type(b))
 if isinstance(b,dict):
  assert a.keys()==b.keys();return sum(compare(a[k],v) for k,v in b.items())
 if isinstance(b,list):
  assert len(a)==len(b);return sum(compare(x,y) for x,y in zip(a,b,strict=True))
 assert a==b;return 0
def token(raw,key):
 text=raw.decode();decoder=json.JSONDecoder();i=text.index('{')+1
 while True:
  while text[i].isspace() or text[i]==',':i+=1
  name,i=decoder.raw_decode(text,i)
  while text[i].isspace():i+=1
  assert text[i]==':';i+=1
  while text[i].isspace():i+=1
  start=i;_,i=decoder.raw_decode(text,i)
  if name==key:return text[start:i].encode()
results=[]
for engine,count,ids in [('duckdb',1429,47),('postgres',2001,68)]:
 report_path=stage/'root-source/conformance/results'/('sql-'+engine+'.json')
 report=json.loads(report_path.read_bytes());assert len(report['results'])==count and all(r['pass'] for r in report['results'])
 assert len({r['ruleId'] for r in report['results']})==ids
 side=Path(str(report_path)+'.vpacc-first.jsonl');rows=[json.loads(line) for line in side.read_bytes().splitlines()]
 assert len(rows)==74 and set(rows[0])=={'installedArtifact'}
 seen=set();n=0;success=0;errors=0;typed=0
 for row in rows[1:]:
  key=(row['ruleId'],row['caseId']);assert key in cases and key not in seen;seen.add(key);r,c=cases[key]
  actual=strict(bytes.fromhex(row['stdoutHex']));expected=strict((root/r['richExpected']).read_bytes());n+=compare(actual,expected)
  if 'error' in expected:errors+=1;assert row['exit']==2
  else:success+=1;assert row['exit']==0 and len(actual['diagnostics'])==17 and set(actual)=={'policyId','raw','confirmed','summary','diagnostics'}
  transport=row['transport'];case_raw=(root/r['sourceCase']).read_bytes()
  if 'typedInput' not in c:
   assert transport['kind']=='original-csv'
   assert Path(transport['originalPath']).relative_to(stage/'root-source').as_posix()==r['sourceInput']
   assert transport['originalSha256']==pins[r['sourceInput']]
   assert bytes.fromhex(transport['bindingHex'])==token(case_raw,'vpaccBinding')
   assert bytes.fromhex(transport['paramsHex'])==(token(case_raw,'params') if 'params' in c else b'null')
  else:
   typed+=1;assert transport['kind']=='original-declared-typed-via-public-json'
   frame=(root/Path(r['sourceCase']).parent/c['typedInput']['path']).read_bytes()
   assert transport['originalSha256']==sha(frame)
   request=b'{"ruleId":'+json.dumps(row['ruleId']).encode()+b',"frame":'+frame+b',"params":'+(token(case_raw,'params') if 'params' in c else b'null')+b',"vpaccBinding":'+token(case_raw,'vpaccBinding')+b'}'
   assert bytes.fromhex(transport['requestHex'])==request
 assert seen==cases.keys() and (success,errors,typed)==(64,9,1)
 results.append({'engine':engine,'ordinaryCases':count,'ordinaryIds':ids,'vpaccSuccesses':success,'vpaccErrors':errors,'typedJsonRoute':typed,'csvRoutes':72,'numericBitComparisons':n,'corpusDigest':report['corpusDigest'],'reportSha256':sha(report_path.read_bytes()),'sidecarSha256':sha(side.read_bytes())})
(out/'receipt.json').write_text(json.dumps({'status':'PASS','source':'7a87f8e9','originalScientificFilesAuthenticated':len(checked),'results':results,'scope':'Saved raw original73 complete bodies, all fields/kinds/binary64 and exact original transport bytes. No candidate replay. Original73 include no scientific signed-zero result witnesses; separate transport controls retain that scope.'},indent=2)+'\n')
print(json.dumps({'status':'PASS','originalFiles':len(checked),'results':results},indent=2))
