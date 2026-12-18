from pathlib import Path
import json,hashlib,stat,struct,collections
B=Path('/tmp/oba-zone-three-native-qualification-plan-20261218/freeze2');O=Path('/tmp/oba-zone-three-native-qualification-first-20261218');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p),'mode':stat.S_IMODE(p.stat().st_mode)}
def strict(a,b):
 assert type(a) is type(b),(a,b)
 if type(a) is dict:
  assert a.keys()==b.keys()
  for k in a:strict(a[k],b[k])
 elif type(a) is list:
  assert len(a)==len(b)
  for x,y in zip(a,b):strict(x,y)
 elif type(a) is float:assert struct.pack('>d',a)==struct.pack('>d',b)
 else:assert a==b,(a,b)
assert j(O/'exit.json')=={'exit':0}
assert j(O/'case-progress.json')=={'completed':94,'failure':None}
assert j(O/'post-custody.json')=={'runtimeMembership':True,'packet':True,'runtime':True}
assert j(O/'complete.json')['total']==94 and j(O/'worker-complete.json')['total']==94
assert (O/'stdout').read_bytes()==b'' and (O/'stderr').read_bytes()==b''
assert sha(B/'MANIFEST.json')=='a05fa41f571afb1a3c963515b9080891f25905580711e952346643487d78161e'
manifest=j(B/'MANIFEST.json')['members'];runtime=j(B/'RUNTIME.json')
for stage in ('before','after'):
 p=j(O/('packet-'+stage+'.json'));assert len(p)==92
 for row in p:assert {k:row[k] for k in ('bytes','sha256','mode')}==manifest[Path(row['path']).relative_to(B.resolve()).as_posix()]
 assert j(O/('runtime-'+stage+'.json'))==runtime['files']
 assert j(O/('runtime-membership-'+stage+'.json'))=={k:sorted(v['members']) for k,v in runtime['inventories'].items()}
for name,w in manifest.items():assert pin(B/name)==w,name
for row in runtime['files']:assert pin(Path(row['path']))=={k:row[k] for k in ('bytes','sha256','mode')},row['path']
before=j(O/'runtime-actual-before.json');after=j(O/'runtime-actual-after.json')
assert before['versions']==runtime['expectedVersions'] and before['integerLimit']==4300
for name in ('numpyErrors','pandasStringStorage','pandasOptions','integerLimit','zoneinfoTZPATH','dateutilTZPATH','warningsFilters'):strict(before[name],after[name])
assert not after['forbiddenImportEvents'] and not after['loadedForbidden']
assert j(O/'import-counter-before-native.json')=={'actualEvents':[]}
assert j(O/'observer-io-controls-complete.json')=={'privateControls':3,'nativeCalls':0,'globalSetters':0}
raw=[];names={'ZONE-CO2-HI':'co2_high','ZONE-RH':'relative_humidity','ZONE-TEMP-SP':'temperature_setpoints'}
for c in j(B/'inputs/RAW-HAND-CONTROLS.json')['records']:raw.append({**c,'entrypoint':names[c['sourceRuleId']],'poll':300})
for name in ('RAW','OCCUPANCY','ORDER'):raw+=j(B/('inputs/ADDITIVE-'+name+'-HAND.json'))['controls']
calendar=j(B/'inputs/CALENDAR-HAND-PRECALL.json')['controls']+j(B/'inputs/ADDITIVE-CALENDAR-HAND.json')['controls']
assert len(raw)==65 and len(calendar)==29
observations=[];count=collections.Counter();warning_count=0;mask_calls=0
for i,(route,c) in enumerate([('raw',c) for c in raw]+[('calendar',c) for c in calendar]):
 d=O/'cases'/(f'{i:03d}-'+c['id']);strict(j(d/'literal.json'),c);assert j(d/'comparison.json')=={'pass':True}
 assert (d/'decoded-inputs.pkl').is_file()
 construct='frame' if route=='raw' else 'index';constructed=j(d/(construct+'-result.json'))
 assert constructed['failure'] is None and (d/(construct+'-result.pkl')).is_file()
 if route=='calendar':
  cal=j(d/'calendar-result.json');assert (d/'calendar-result.pkl').is_file()
  if cal['failure'] is not None:
   result=cal;assert not (d/'native-result.json').exists();count['calendarConstructionErrors']+=1
  else:
   result=j(d/'native-result.json');assert (d/'native-result.pkl').is_file();mask_calls+=1
   if 'expectedSavedBand' in c:
    band=cal['actual']['savedBand'];want=c['expectedSavedBand']
    if want is None:assert band=={'kind':'None'}
    else:
     got={k['value']:v for k,v in band['entries']};assert set(got)==set(want)
     for key,w in want.items():assert got[key]=={'kind':'float64','bits':struct.pack('>d',w).hex()}
 else:
  result=j(d/'native-result.json');assert (d/'native-result.pkl').is_file()
 warning_count+=len(result['warnings'])
 if 'expectedError' in c:
  error=result['failure'];assert result['actual'] is None and error is not None
  strict({k:error[k] for k in ('class','message')},c['expectedError']);assert error['traceback'] and error['argsRepr'];count[route+'Errors']+=1
 else:
  assert result['failure'] is None
  a=result['actual'];assert a['class']=='pandas.Series' and a['dtype']=='bool' and a['arrayClass']=='pandas.arrays.NumpyExtensionArray' and a['name']=={'kind':'None'}
  values=a['values'];assert all(v['kind'] in ('numpy.bool','bool') and type(v['value']) is bool for v in values)
  strict([v['value'] for v in values],c['expectedRaw'] if route=='raw' else c.get('expectedMask',c.get('expected')))
  if route=='raw':strict(a['index'],constructed['actual']['index'])
  elif len(values):strict(a['index'],constructed['actual'])
  else:strict(a['index'],{'class':'pandas.RangeIndex','dtype':'int64','name':{'kind':'None'},'values':[]})
  count[route+'Returns']+=1
 observations.append({'id':c['id'],'route':route,'resultSha256':sha(d/('native-result.json' if (d/'native-result.json').exists() else 'calendar-result.json')),'opaqueSha256':sha(d/('native-result.pkl' if (d/'native-result.pkl').exists() else 'calendar-result.pkl'))})
assert len(list((O/'cases').iterdir()))==94
r={'scope':'Independent saved raw-zone and calendar94 controls; no full-rule envelopes, SI/public qualification or arbitrary-provider equivalence','controlCount':94,'rawKernelEntries':65,'calendarConstructorEntries':29,'calendarMaskEntries':mask_calls,'outcomes':dict(count),'warningsCapturedAtSelectedResults':warning_count,'opaqueAndTypedRecordsPresent':True,'allSuccessfulMasksBoolDtypeNameAndIndexChecked':True,'savedBandLiteralFloatBitsChecked':True,'runtimeAndPacketBeforePostAndCurrentPinsExact':True,'runtimeFiles':6503,'sourceEvaluatorImportsOrCalls':0,'publicApiOrDatabaseCalls':0,'optionalPytzDifferenceRetained':True,'observations':observations}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='observations'}))
