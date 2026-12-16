from pathlib import Path
import collections,gzip,hashlib,json,math,struct,urllib.request
P=Path('/tmp/oba-szvav-bank-capture-first630-profile-20261216');OLD=Path('/tmp/oba-szvav-f8add-first630-profile-20261216');CO=Path('/tmp/oba-szvav-f8add-first630-inputs-20261216');OUT=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
load=lambda p:json.loads(p.read_bytes())
def exact(a,b):
 if isinstance(a,bool) or isinstance(b,bool):assert type(a) is type(b) and a==b
 elif isinstance(a,(int,float)) and isinstance(b,(int,float)):assert struct.pack('>d',float(a))==struct.pack('>d',float(b))
 elif isinstance(a,dict):
  assert isinstance(b,dict) and a.keys()==b.keys()
  for k in a:exact(a[k],b[k])
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b)
  for x,y in zip(a,b):exact(x,y)
 else:assert type(a) is type(b) and a==b
before,after=load(P/'before.json'),load(P/'after.json');index=load(CO/'index.json');assert sha((CO/'index.json').read_bytes())==before['cohortIndexSha256']=='c5e88503d698dbdf3c069d355c8763d7fba1f47b5418ab8b67c179f1ec281fe5'
assert before['sourceHead']==before['harnessHead']=='f8323b20d2c89ecc6c6345cfd9ab5d2576963bdf' and before['dirty']==''
assert before['wasmSha256']=='a90a8b62754e34180a1e42d7625a914251ea0e8872ea2ef3237936cf3a2494ce'
assert after['changed']==[] and after['filesChecked']==len(before['inventory'])==101509
assert before['HTTP']==after['HTTP'];assert load(P/'quiet-go.json')['go']=='FIRST_TYPED630 unchanged harness guard ONCE';assert load(P/'first-exit.json')['exitCode']==1
sentinel=load(P/'first-campaign/CAMPAIGN_STARTED.json');assert sentinel['beforeSha256']==sha((P/'before.json').read_bytes())
assert (sentinel['warmups'],sentinel['uiSamples'],sentinel['workerSamples'],sentinel['rules'],sentinel['total'],sentinel['unchangedLimits'])==(0,20,25,14,630,[5,16.7])
bases={'source':Path(before['sourceRoot']),'harness':Path(before['harnessRoot']),'shipping':Path(before['shippingRoot']),'cohorts':CO};cache={};seen=set()
for rec in before['inventory']:
 assert rec['path'] not in seen;seen.add(rec['path']);label,rel=rec['path'].split('/',1);f=(bases[label]/rel).resolve()
 if f not in cache:
  body=f.read_bytes();cache[f]=(len(body),sha(body))
 assert cache[f]==(rec['bytes'],rec['sha256']),str(f)
for rec in before['HTTP']:
 b=urllib.request.urlopen(rec['url']).read();assert len(b)==rec['bytes'] and sha(b)==rec['sha256']
pins={f['path']:f for f in index['files']};stats=[];exports=[];total=0
assert [r['ruleId'] for r in index['rules']]==[f'g36.szvav.fc{i:02}' for i in range(2,16)]
for rule in index['rules']:
 rid=rule['ruleId'];folder=P/'first-campaign'/rid;result=load(folder/'first-result.json');samples=[json.loads(x) for x in (folder/'samples.jsonl').read_text().splitlines()]
 assert samples==result['ui']['samples']+result['worker']['samples'] and len(samples)==45
 assert result['proofErrors']==[] and result['budgetsUnchanged'] is True
 assert [s['sample'] for s in samples]==list(range(1,46)) and all(s['complete'] is True for s in samples)
 obs=result['observed'];assert obs['workers']==2 and obs['evaluateRPCs']==45 and obs['errors']==[]
 counts=collections.Counter(x['type'] for x in obs['calls']);assert counts['evaluate']==45 and counts['boot']==1 and counts['export']==2
 assert len(obs['snapshots'])==45 and all(s['rowCount']==2000 and s['segmentCount']==1999 for s in obs['snapshots'])
 assert len({s['token'] for s in obs['snapshots']})==45
 requests=[]
 for item in rule['ui']+rule['worker']:
  for key in ['request','expected','presentation']:
   name=item[key];raw=(CO/name).read_bytes();assert sha(raw)==pins[name]['sha256'];body=gzip.decompress(raw);assert sha(body)==pins[name]['rawSha256']
   if key=='request':requests.append(sha(body))
 assert requests==obs['requestHashes']==[x['requestSha256'] for x in obs['calls'] if x['type']=='evaluate']
 row={'ruleId':rid}
 for phase,n,budget in [('ui',20,16.7),('worker',25,5)]:
  data=result[phase];xs=data['samples'];assert len(xs)==n and all(x['phase']==phase for x in xs)
  values=sorted(x['elapsedMs'] for x in xs);assert all(type(v) in (int,float) and math.isfinite(v) and v>=0 for v in values)
  expected={'warmups':0,'count':n,'p95':values[math.ceil(n*.95)-1],'median':values[n//2],'maximum':values[-1],'budgetMs':budget,'allComplete':True,'pass':values[math.ceil(n*.95)-1]<budget}
  for k,v in expected.items():assert data[k]==v,(rid,phase,k)
  row[phase+'P95']=expected['p95'];row[phase+'Cold']=xs[0]['elapsedMs'];row[phase+'Pass']=expected['pass']
 assert samples[0]['coldScope']=='first UI includes worker creation/init; no seed'
 assert samples[20]['coldScope']=='first scientific call in fresh boot-ready worker'
 row['pass']=row['uiPass'] and row['workerPass'];prior=load(OLD/'first-campaign'/rid/'first-result.json');row['historicalF8UiP95']=prior['ui']['p95'];row['historicalF8WorkerP95']=prior['worker']['p95'];previous=load(Path('/tmp/oba-szvav-typed-first630-profile-20261216/first-campaign')/rid/'first-result.json');row['priorTypedUiP95']=previous['ui']['p95'];row['priorTypedWorkerP95']=previous['worker']['p95'];priorInput=load(Path('/tmp/oba-szvav-input-map-first630-profile-20261216/first-campaign')/rid/'first-result.json');row['priorInputMapUiP95']=priorInput['ui']['p95'];row['priorInputMapWorkerP95']=priorInput['worker']['p95'];stats.append(row)
 for phase,item in [('ui',rule['ui'][19]),('worker',rule['worker'][24])]:
  request=gzip.decompress((folder/f'{phase}-original-request.json.gz').read_bytes());assert request==gzip.decompress((CO/item['request']).read_bytes())
  raw=gzip.decompress((folder/f'{phase}-complete-native.json.gz').read_bytes());expected=gzip.decompress((CO/item['expected']).read_bytes());exact(json.loads(raw,parse_int=float,parse_float=float),json.loads(expected,parse_int=float,parse_float=float))
  assert raw==gzip.decompress((OLD/'first-campaign'/rid/f'{phase}-complete-native.json.gz').read_bytes())
  exports.append({'ruleId':rid,'phase':phase,'sample':item['sample'],'requestSha256':sha(request),'rawSha256':sha(raw),'strictCompleteHand':True,'exactHistoricalF8Bytes':True})
 total+=len(samples)
assert total==630 and len(stats)==14 and len(exports)==28 and sum(r['pass'] for r in stats)==7
pw=load(P/'first-campaign/playwright.json');assert pw['stats']['expected']==7 and pw['stats']['unexpected']==7 and pw['stats']['skipped']==0 and pw['errors']==[]
(OUT/'statistics.json').write_text(json.dumps({'samples':total,'results':stats,'exports':exports,'frozenMembersIndependentlyRehashed':len(seen),'uniquePhysicalFilesRehashed':len(cache),'savedPostDrift':after['changed'],'HTTPIndependentlyFetched':len(before['HTTP']),'allProofErrorsEmpty':True,'firstMismatch':None,'timingOrKernelReplay':False},indent=2)+'\n')
lines=['| Rule | Worker p95 ms | UI p95 ms | Cold worker ms | Cold UI ms | Pass |','|---|---:|---:|---:|---:|---|']
for x in stats:lines.append(f"| {x['ruleId'].rsplit('.',1)[-1]} | {x['workerP95']:.3f} | {x['uiP95']:.3f} | {x['workerCold']:.3f} | {x['uiCold']:.3f} | {'yes' if x['pass'] else 'no'} |")
(OUT/'table.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines));print('Audit PASS:630 retained attempts,14results,28full exports,101509 frozen members;7 timing passes7 failures; no rerun.')
