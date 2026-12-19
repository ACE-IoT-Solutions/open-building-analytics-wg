"""Saved-only independent reviewer. No scientific constructors/evaluators."""
import hashlib,json,math,os,pathlib,stat,struct,sys,traceback
from graph import read,same,cells,range_index,whole,COUNTS,CLASSES
BASE=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-source5-first-20261218')
ACTOR=pathlib.Path('/tmp/oba-zone-three-canonical-qualification-actor-20261218-successor3')
OUT=pathlib.Path('/tmp/oba-zone3-first-saved-peer-20261218')
SOURCE=pathlib.Path('/tmp/oba-zone-three-canonical-native-source-20261218/source-successor5')
HAND=pathlib.Path('/tmp/oba-zone-three-canonical-contract-hand-20261218/freeze3')
obj=lambda p:json.loads(p.read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest()
def snapshot():
 errors=[];rows={}
 for name,want in obj(ACTOR/'PRECALL-INVENTORY.json').items():
  p=pathlib.Path(name)
  try:
   st=p.lstat();row={'mode':stat.S_IMODE(st.st_mode),'kind':stat.S_IFMT(st.st_mode)}
   if p.is_symlink():
    row.update(target=os.readlink(p),resolved=str(p.resolve()))
    if p.is_file():row['targetSHA256']=sha(p.read_bytes())
   elif p.is_file():
    b=p.read_bytes();row.update(bytes=len(b),sha256=sha(b))
   rows[name]=row
  except BaseException:errors.append({'path':name,'traceback':traceback.format_exc()})
 return {'files':rows,'errors':errors}
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2,ensure_ascii=True)+'\n')
BEFORE=snapshot();write('runtime-before.json',BEFORE)
assert not BEFORE['errors']
same(BEFORE['files'],obj(ACTOR/'PRECALL-INVENTORY.json'))
index=obj(pathlib.Path('/tmp/oba-zone-three-canonical-root-outer-first-20261218/saved-output-index.json'))
assert len(index)==561
for name,pin in index.items():
 b=(BASE/name).read_bytes();assert sha(b)==pin['sha256'] and len(b)==pin['bytes']
write('inputs-before.json',{'outputIndexSha256':sha(json.dumps(index,sort_keys=True).encode()),'reviewSource':{f.name:sha(f.read_bytes()) for f in OUT.glob('*.py')},'runtime':{'executable':sys.executable,'version':sys.version,'flags':repr(sys.flags)}})
payload={}
for f in sorted(BASE.glob('*.opaque.pickle')):
 p=read(f.read_bytes());assert set(p)=={'actual','error','warnings'};assert p['error'] is None and p['warnings']==[]
 text=obj(BASE/(f.name.removesuffix('.opaque.pickle')+'.error-warnings.json'));same(text,{'error':None,'warnings':[]})
 payload[f.name.removesuffix('.opaque.pickle')]=p['actual']
assert len(payload)==153
hands=obj(HAND/'HAND21.json')['cases']+obj(HAND/'WEATHER-AUX-QUALITY-HAND6.json')['cases'];lookup={h['id']:h for h in hands}
for h in hands:whole(payload[h['id']],h)
pre=pathlib.Path('/tmp/oba-zone3-successor5-preedit-20261218')
absence=obj(pre/'ABSENCE-HAND5.json')['cases'];extra=[]
for c in absence:
 h=lookup[c['wholeBodyReference']['caseId']];name='absence-'+c['id'];a=payload[name]
 same(list(a['bound'].columns),c['effective']);same(list(a['carriers']),c['expectedCarrierKeys']);same(list(a['bound'].attrs['role_units']),c['expectedRoleUnitKeys'])
 for r in c['missing']:
  assert r not in a['bound'].attrs['_canonical_unit_witnesses'];assert r not in a['prepared'].attrs['_canonical_numeric_reasons']
 named='absence-whole-api-'+c['id']
 if named in payload:
  whole(payload[named],h);extra.append(named)
  if type(c['quality']) is dict:
   q=payload[named]['metrics']['quality'];same(q['valid_sample_count'],c['quality']['valid_sample_count']);same(q['invalid_sample_count'],c['quality']['invalid_sample_count']);same(list(q['roles']),c['quality']['roles']);same(payload[named]['status'],c['quality']['resultStatus'])
assert len(extra)==3
stage=0
for folder,file in [('binding-controls-before-successor3','BINDING-HAND17.json'),('config-type-controls-before-successor3','CONFIG-TYPE-HAND11.json'),('quantity-type-controls-before-successor3','HAND-QUANTITY2.json')]:
 for h in obj(SOURCE/'controls'/folder/file)['cases']:
  a=payload['stage-'+h['id']]
  if 'expected' in h:same(a,h['expected'])
  else:same(a,{h['role']:h['binding']} if 'role' in h else h['binding'])
  poison='poison-'+h['id']
  if poison in payload:same(payload[poison],h['expected'])
  for stem in ('stage-','poison-'):
   f=BASE/(stem+h['id']+'.key-str-calls.json')
   if f.exists():assert obj(f)['total']==0
  stage+=1
quality=0
for h in obj(SOURCE/'controls/carrier-controls-before-successor3/HAND-CARRIER5.json')['cases']:
 a=payload['stage-'+h['id']];role=a.columns[0];range_index(a.index,len(h['inputCells']))
 assert str(a[role].dtype)==h['expectedDtype'];cells(a[role].tolist(),h['expectedCells']);same(a.attrs['_canonical_numeric_reasons'][role].tolist(),h['expectedReasons'])
 original=a.attrs['_canonical_original_carriers'][role];assert str(original.dtype)==h['expectedOriginalCarrierDiagnostics']['dtype'];cells(original.tolist(),h['expectedOriginalCarrierDiagnostics']['cells'])
 for r in h['expectedAfterPhysicalQuality']['roles']:
  q=payload['quality-'+h['id']+'-'+r];assert str(q[0].dtype)==h['expectedAfterPhysicalQuality']['dtype'];cells(q[0].tolist(),h['expectedAfterPhysicalQuality']['cells']);range_index(q[0].index,len(h['inputCells']));quality+=1
 stage+=1
plots=obj(SOURCE/'controls/plot-controls-extended-before-successor3/HAND-PLOT3.json')['cases'];plots.append(obj(SOURCE/'controls/plot-type-control-before-successor3/HAND-DERIVED-PLOT1.json'))
for h in plots:
 a=payload['stage-'+h['id']];assert set(a)==set(h['expectedPlots'])
 for r,e in h['expectedPlots'].items():
  assert str(a[r].dtype)==e['dtype'];same([None if type(v) is float and math.isnan(v) else v for v in a[r].tolist()],e['values'])
  if 'name' in e:same(a[r].name,e['name'])
 stage+=1
for h in obj(SOURCE/'controls/negative-controls-before-successor4/HAND-NEGATIVE9.json')['cases']:
 a=payload['stage-'+h['id']];same([None if type(v) is float and math.isnan(v) else v for v in a[0].tolist()],h['expectedNormalizedValues']);same(a[1].tolist(),h['expectedValid']);same(a[2]['reason_counts'],h['expectedReasonCounts']);same(a[2]['valid_sample_count'],h['expectedValidCount']);same(a[2]['invalid_sample_count'],h['expectedInvalidCount']);stage+=1
assert stage==48 and quality==9
for h in obj(pre/'SIGNAL-VARIANT-HAND9.json')['cases']:
 name='signal-'+h['id'];a=payload[name];r=list(a['bound'].columns)[0];raw=a['raw']['x'];bound=a['bound'];prepared=payload[name+'-semantic']
 assert str(raw.dtype)==h['inputDtype'];cells(raw.tolist(),h['input'])
 for f in (bound,prepared):assert str(f[r].dtype)==h['expectedEffectiveDtype'];cells(f[r].tolist(),h['expectedEffective']);range_index(f.index,len(h['input']))
 same(prepared.attrs['_canonical_numeric_reasons'][r].tolist(),h['expectedReasons'])
 witnesses=bound.attrs['_canonical_unit_witnesses'];assert (r in witnesses)==h['expectedUnitWitness']
 if h['expectedUnitWitness']:
  w=witnesses[r];cells(w['original'].tolist(),h['input']);cells(w['effective'].tolist(),h['expectedEffective']);same(w['sourceUnit'],h['sourceUnit']);same(w['canonicalUnit'],h['unit']);same(w['operation'],'divide100');same(bound.attrs['_canonical_conversion_reasons'][r].tolist(),h['expectedReasons'])
# Independent worksheet expected bit literals, not execution of the actor arithmetic.
worksheet=(HAND/'CONVERSION-WORKSHEET.md').read_text();rows={}
for line in worksheet.splitlines():
 if line.startswith('| C'):
  cols=[x.strip() for x in line.split('|')];rows[cols[1]]=cols[3]
for k,e in rows.items():
 a=payload['transport-'+k]
 if k=='C16':same(a,False)
 elif k=='C17':same(a,[24.0,20.0])
 else:assert struct.pack('>d',a).hex()==e.split()[0].rstrip(','),(k,a,e)
assert len(rows)==18
selector=obj(pathlib.Path('/tmp/oba-zone-three-weather-parent-saved-review-20261218/receipt.json'))['finiteHumidityInputIds'];inputs=obj(pathlib.Path('/tmp/oba-zone-three-weather-oracle-proposal-20261218/actor-freeze2/INPUTS.json'))['cases'];selected=[c for c in inputs if c['id'] in selector];assert len(selected)==17
for name,fn in [('dewpoint','dewpoint_c_from_db_rh'),('wetbulb','wetbulb_c_stull')]:
 a=payload['weather-'+name];saved=obj(pathlib.Path('/tmp/oba-zone-three-weather-formula-oracle-successor2-first-20261218')/fn/'returned.json');assert str(a.dtype)==saved['dtype'];same(a.name,saved['name']);same(a.index.name,saved['indexName']);same(a.index.tolist(),[c['index'] for c in selected])
 for v,c in zip(a.tolist(),selected):
  expect=saved['values'][c['index']]
  if expect['class']=='NaN':assert math.isnan(v)
  else:assert struct.pack('>d',v).hex()==expect['bits'];COUNTS['finiteBits']+=1
same(obj(BASE/'options-before.json'),obj(BASE/'options-after.json'))
savedbefore=obj(BASE/'custody-before.json');savedafter=obj(BASE/'custody-after.json');same(savedbefore,savedafter);same(savedbefore,BEFORE)
allowed={str(pathlib.Path(p).resolve()) for p in BEFORE['files']}
origins=obj(BASE/'origins-after.json')
for name,info in origins.items():
 if info['file']:assert str(pathlib.Path(info['file']).resolve()) in allowed,(name,info)
 assert name.split('.')[0] not in {'open_fdd'}
assert not any(n.split('.')[0] in {'canonical_zone3','pandas_zone3_full','pandas_zone3','zone_shared','open_fdd'} for n in sys.modules)
AFTER=snapshot();write('runtime-after.json',AFTER);same(BEFORE,AFTER)
for name,pin in index.items():b=(BASE/name).read_bytes();assert len(b)==pin['bytes'] and sha(b)==pin['sha256']
write('receipt.json',{'scope':'SAVED ONLY; trusted pickle reading, no evaluators/constructors/scientific recomputation/replay','wholeGraphs':30,'stageControls':48,'qualitySubcallsComparedDeclaredFields':9,'signalControls':9,'signalBoundAndSemanticObservations':18,'absenceStages':5,'transportWorksheetOperations':18,'weatherVectors':2,'weatherRowsEach':17,'opaquePayloads':153,'errorRecords':0,'warningRecords':0,'outputPins':561,'custodyEntries':len(BEFORE['files']),'allRuntimeAndRawBytesUnchanged':True,'comparisons':COUNTS,'loadedPickleClasses':[list(v) for v in sorted(CLASSES)],'pandasVersion':sys.modules['pandas'].__version__,'numpyVersion':sys.modules['numpy'].__version__,'unverified':['internal W1/W2 weather sidecars absent from API return','internal W4 semantic view absent from API return','quality subcall fields without independent frozen expected values','broader clock/calendar/provider/domain/current installed admission'],'verdict':'BOUNDED_SAVED_PASS'})
print('BOUNDED_SAVED_PASS')
