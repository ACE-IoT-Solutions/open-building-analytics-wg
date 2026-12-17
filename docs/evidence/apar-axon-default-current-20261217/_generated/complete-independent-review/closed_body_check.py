"""Independent saved default body/membership audit, never executes a detector."""
from pathlib import Path
import json,hashlib,struct,collections
P=Path('/tmp/oba-apar-axon-default-current-closed-20261217');s=P/'source';O=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
def exact(a,b):
 if type(b)in(int,float):assert type(a)in(int,float)and struct.pack('>d',float(a))==struct.pack('>d',float(b)),(a,b)
 elif isinstance(b,dict):
  assert isinstance(a,dict)and a.keys()==b.keys()
  for k,v in b.items():exact(a[k],v)
 elif isinstance(b,list):
  assert isinstance(a,list)and len(a)==len(b)
  for x,y in zip(a,b):exact(x,y)
 else:assert type(a)is type(b)and a==b,(a,b)
report=read(P/'normal59-closed-first.json');results=report['results'];pairs=[(r['ruleId'],r['caseId'])for r in results];assert len(pairs)==len(set(pairs))==1769
cards={};expected=[]
for q in sorted((s/'rules').glob('*/*/card.yaml')):
 c=read(q);cards[c['id']]=q
 if c['implementations']['axon']['status']!='not_implemented':expected.extend((c['id'],read(p)['id'])for p in sorted(q.parent.glob('vectors/*/case.json')))
assert collections.Counter(expected)==collections.Counter(pairs)and len({r for r,c in pairs})==59
assert all(r['pass']is True and not r['differences']and r['level']==2 for r in results)
dataset=read(s/'docs/evidence/apar-axon-private-source-20261216/_generated/cases351.json');assert len(dataset)==351
f=next((s/'packages/axon/build').glob('apar-normal-*'));rawcount=0
# Preserve raw object substrings: all18 UUID batches map directly to frozen351 order.
for start in range(0,351,20):
 raw=(f/f'batch-{start:03}.stdout.txt').read_text();text=raw.split('OBA_BEGIN\n',1)[1].split('\nOBA_END',1)[0];items=json.loads(text);rows=dataset[start:start+20];assert len(items)==len(rows)
 label=read(f/f'batch-{start:03}.invocation.json')['label'];assert raw==(P/'source/packages/axon/build/generated'/(label+'-stdout.log')).read_text()
 position=1
 for row,actual in zip(rows,items):
  while text[position].isspace() or text[position]==',':position+=1
  _,end=json.JSONDecoder().raw_decode(text,position)
  saved=f/row['ruleId']/row['caseId']/'actual-native.json'
  assert text[position:end].encode()==saved.read_bytes()
  exact(actual,read(saved));rawcount+=1;position=end
captures=[]
for language in ['python','rust']:
 c=read(s/f'docs/evidence/apar-r-native-20261216/_generated/{language}-frozen351.json');c=c['results']if isinstance(c,dict)else c;captures.append({(r['ruleId'],r['caseId']):r['output']for r in c})
for row in dataset:
 folder=f/row['ruleId']/row['caseId'];actual=read(folder/'actual-native.json');assert set(actual)=={'raw','confirmed','summary','diagnostics','timeline'}
 for item in row['files']:assert sha((s/item['path']).read_bytes())==item['sha256']==sha((folder/Path(item['path']).name).read_bytes())
 wanted=read(folder/'expected.json');assert set(wanted)=={'raw','confirmed','summary'};exact({k:actual[k]for k in wanted},wanted)
 for capture in captures:exact(actual,capture[(row['ruleId'],row['caseId'])])
# Existing canonical parsed bodies and complete raw records, identity-linked directly.
generated=P/'source/packages/axon/build/generated';raw=(generated/'batch-stdout.log').read_text().split('OBA_BEGIN\n',1)[1].split('\nOBA_END',1)[0];records=json.loads(raw);canonical=read(generated/'actual.json');assert len(records)==len(canonical)==1005
for record,actual in zip(records,canonical):
 q=cards[record['ruleId']].parent/'vectors'/record['caseId'];wanted=read(q/'expected.json');case=read(q/'case.json');assert actual['raw']==wanted['raw']and actual['confirmed']==wanted['confirmed']
 for key,value in wanted['summary'].items():
  found=actual['summary'][key]
  if type(value)in(int,float):assert abs(found-value)<=case['tolerance']['absoluteSeconds']
  else:exact(found,value)
 decoded={'raw':[r.get('raw')for r in record['rows']],'confirmed':[r.get('confirmed')for r in record['rows']], 'summary':{'status':record['summary']['status'],'reason':record['summary'].get('reason'),**{k:None if record['summary'][k]is None else float(record['summary'][k])for k in ('activeSeconds','coveredSeconds','faultSeconds')}},'diagnostics':{k:[None if r.get(k)is None else float(r[k])for r in record['rows']]for k in record['diagnosticNames']},'timeline':{'timestamps':[None if r['epoch']is None else float(r['epoch'])for r in record['timeline']],'raw':[r.get('raw')for r in record['timeline']],'confirmed':[r.get('confirmed')for r in record['timeline']]}}
 exact(actual,decoded)
for line in (generated/'source-actual.jsonl').read_text().splitlines():
 row=json.loads(line);wanted=read(cards[row['ruleId']].parent/'vectors'/row['caseId']/'expected.json');exact(row['default'],wanted);exact({k:row['captured'][k]for k in wanted},wanted)
sourcecount=len((generated/'source-actual.jsonl').read_text().splitlines());assert sourcecount==413

out={'result':'bounded saved SCIENCE/REPORT MEMBERSHIP CLEAR','currentRootDigest':'separately verified7e23 current; actual new producer source epoch','normal':{'rules':59,'cases':1769,'digest':report['corpusDigest'],'sha256':sha((P/'normal59-closed-first.json').read_bytes())},'aparOriginal3fields':351,'aparBothFrozen5fieldRegression':351,'aparExactRawObjectByteCaptures':rawcount,'UUIDBatches':18,'canonical1005FullRawToParsed':1005,'sourceParsedDefaultCaptured':sourcecount,'limits':['original APAR oracle three fields; extra two regression only','earlier Source413 raw batches overwritten; parsed pairs all retained','no current runtime inspection or native execution; no report restamp/promotion']}
(O/'closed-body-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
