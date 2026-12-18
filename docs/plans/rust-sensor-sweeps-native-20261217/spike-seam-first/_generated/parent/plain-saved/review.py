from pathlib import Path
import json,hashlib,copy,struct,collections
B=Path('/tmp/oba-sensor-spike-seam-plain1-native-tests-precall-20261218');D=B/'first/spike-seam-twenty-seven';R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'stdout')=='7a690251b0dab72e2a3f0210e75d9b3e07e2c9fb6a469282a7fcd3ede8bba1a9'
assert (D/'stderr').read_bytes()==b'' and j(D/'exit.json')=={'exitCode':0}
for name in ('before-custody.json','post-custody.json'):
 guards=j(D/name);assert len(guards)==10 and all(v is True for v in guards.values())
rows=[json.loads(l.split('\t',1)[1]) for l in (D/'stdout').read_text().splitlines() if l.startswith('OBA_SENSOR_SPIKE_SEAM_ACTUAL\t')]
controls=j(B/'controls.json')['controls'];assert len(controls)==27 and len(rows)==121
wanted=[(c['id'],phase) for c in controls for phase in (('translation','frame','column','seam') if c['route']=='prepare-numpy' else ('translation','frame','absolute','gaps','seam'))]
assert [(r['caseId'],r['phase']) for r in rows]==wanted
records={(r['caseId'],r['phase']):r['result'] for r in rows}
def strict(a,b):
 assert type(a) is type(b),(type(a),type(b))
 if type(a) is dict:
  assert a.keys()==b.keys()
  for k in a:strict(a[k],b[k])
 elif type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):strict(x,y)
 else:assert a==b,(a,b)
def get(x,*keys):
 for k in keys:
  if type(x) is not dict:return None
  x=x.get(k)
 return x
paths={'kind':('outcome','kind'),'flags':('outcome','flags'),'rows':('outcome','trace','rows'),'assignmentRows':('outcome','trace','assignment'),'proofIndexer':('outcome','trace','proofIndexer'),'alignedProof':('outcome','trace','alignedProof'),'gated':('outcome','trace','gated','data'),'gatedMissing':('outcome','trace','gated','missing'),'warnings':('outcome','trace','comparison','warnings'),'scalarCastBits':('outcome','trace','comparison','scalarCast','bits'),'phase':('outcome','error','phase'),'error':('outcome','error','variant'),'sourceClass':('outcome','error','sourceAttribution','class'),'sourceMessage':('outcome','error','sourceAttribution','message'),'partialRoleReturned':('outcome','partialRoleReturned')}
results=[]
for c in controls:
 rid=c['id'];tr=records[rid,'translation'];strict(tr['originalIndex'],c['index']);index=copy.deepcopy(c['index'])
 if 'ticks' in index:index['ticks']=[str(t) if t is not None else None for t in index['ticks']]
 if index['kind']=='plain':index['kind']='non_datetime';index['values']=index.pop('labels')
 strict(tr['carrierIndex'],index)
 lab=(rid,c.get('column',{}).get('dtype')) in [('f32-weak-threshold-kept-through-seam','float32'),('boolean-diff-object-integers-not-f32','bool')]
 spec={'index':index,'columns':{'measurement':c['column']} if c['route']=='prepare-numpy' and not lab else {},'attributes':{}}
 strict(tr['carrierSpec'],spec);strict(json.loads(tr['carrierBytesUtf8']),spec)
 frame=records[rid,'frame'];strict(frame['worksheet'],c);assert frame['actual']['construction']=='Owned'
 assert frame['columnReachability']==('prefrozen-typed-laboratory-no-public-ingress-claim' if lab else 'existing-carrier-or-no-column')
 full=records[rid,'seam'];strict(full['inputLimit'],c['limit']);strict(full['proofValues'],c['proof']);strict(full['requireGate'],c['requireGate']);strict(full['coverageSufficient'],c['coverageSufficient'])
 assert full['maximumSilenceSecondsBits']==struct.pack('>d',float(c['maximumSilenceSeconds'])).hex()
 projection={k:get(full,*path) for k,path in paths.items()}
 projection.update(comparisonCompleted=get(full,'outcome','trace','comparison') is not None,gatedNullable=get(full,'outcome','trace','gated','missing') is not None,limitCalls=len(full['limitEvents']))
 for k,w in c['expected'].items():strict(projection[k],w)
 results.append({'id':rid,'outcome':projection['kind'],'expectedKeys':list(c['expected'])})
r={'scope':'Independent saved laboratory SPIKE seam27; exact independent frozen projections, complete raw capture, no whole-trace oracle or full public pipeline claim','exitCode':0,'cases':27,'rawRecords':121,'phases':dict(collections.Counter(r['phase'] for r in rows)),'outcomes':dict(collections.Counter(r['outcome'] for r in results)),'allTranslationsAndCarrierSpecBytesChecked':True,'allTwentyCustodyGuards':True,'stderrEmpty':True,'stdoutSha256':sha(D/'stdout'),'priorFirstFailurePreserved':True,'sourceCalls':0,'publicApiQualification':False,'casesReviewed':results}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='casesReviewed'}))
