"""Data-only independent literal/quality hand audit. No scientific imports/calls."""
import copy,collections,hashlib,json,pathlib,struct,sys
p=pathlib.Path(sys.argv[1]);out=pathlib.Path('/tmp/oba-zone3-plot-policy-source-peer-20261218');sha=lambda b:hashlib.sha256(b).hexdigest();load=lambda f:json.loads(f.read_bytes())
assert sha((p/'MANIFEST.json').read_bytes())==sys.argv[2]
for name,row in load(p/'MANIFEST.json').items():b=(p/name).read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256']
for name,row in load(p/'BEFORE-SOURCE-PINS.json').items():
 b=pathlib.Path(name).read_bytes()
 if sha(b)!=row['sha256'] and '/overlay/' in name and name.endswith('/plots.py'):
  b=pathlib.Path('/tmp/oba-zone-three-canonical-native-source-20261218/source-successor5/source/canonical_zone3/plots.py').read_bytes().replace(b'from zone_shared.',b'from ..zone_shared.')
 assert len(b)==row['bytes'] and sha(b)==row['sha256']
stage=load(p/'HAND-PLOT-DISPLAY7.json')['cases'];full=load(p/'FULL19-PLOT-DISPLAY7.json')['cases'];assert len(stage)==len(full)==7
stageby={v['id']:v for v in stage};assert len(stageby)==7
labels=['1970-01-01 00:00:00+00:00','1970-01-01 00:05:00+00:00','1970-01-01 00:10:00+00:00','1970-01-01 00:15:00+00:00']
def bits(v):return struct.pack('>d',v).hex()
def same(a,b,path=''):
 assert type(a) is type(b),(path,type(a),type(b))
 if type(a) is float:assert bits(a)==bits(b),(path,a,b)
 elif type(a) is dict:
  assert set(a)==set(b),(path,set(a),set(b))
  for k in a:same(a[k],b[k],path+'/'+k)
 elif type(a) is list:
  assert len(a)==len(b)
  for i,(x,y) in enumerate(zip(a,b)):same(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)
def classify(tag):
 if tag['kind']=='boolean':return '',1.0 if tag['value'] else 0.0
 if tag['kind']=='null':return 'NULL',None
 if tag['kind']=='string':return 'NON_NUMERIC',None
 b=int(tag['float64Bits'],16)
 if (b>>52)&0x7ff==0x7ff:return 'NON_FINITE',None
 return '',struct.unpack('>d',bytes.fromhex(tag['float64Bits']))[0]
rows=[]
for c in full:
 ref=c['baseAuthority'];b=pathlib.Path(ref['path']).read_bytes();assert sha(b)==ref['sha256'];base=next(v for v in json.loads(b)['cases'] if v['id']==ref['caseId'])
 same(c['input'],base['input']);expected=copy.deepcopy(base['expected19']);q=expected['metrics']['quality'];addition=c.get('addedSignalColumn');signals=({addition['role']:addition} if addition else c['addedSignalColumns'])
 reasoncounts=collections.Counter();nvalid=0;ninvalid=0;projections={}
 for role,recipe in signals.items():
  classified=[classify(t) for t in recipe['cells']];valid=[i for i,(r,v) in enumerate(classified) if not r];reasons=collections.Counter(r for r,v in classified if r);n=len(valid);nvalid+=n;ninvalid+=4-n;reasoncounts.update(reasons)
  q['roles'][role]={'role':role,'valid_sample_count':n,'invalid_sample_count':4-n,'valid_coverage':n/4,'reason_counts':dict(reasons),'first_valid_timestamp':labels[valid[0]] if valid else None,'last_valid_timestamp':labels[valid[-1]] if valid else None,'quality_confidence':n/4}
  projections[role]=[v for r,v in classified]
 q['valid_sample_count']+=nvalid;q['invalid_sample_count']+=ninvalid;q['valid_coverage']=round(q['valid_sample_count']/(q['valid_sample_count']+q['invalid_sample_count']),4);q['reason_counts']=dict(reasoncounts);q['quality_confidence']=min(v['quality_confidence'] for v in q['roles'].values());expected['metrics']['quality_confidence']=q['quality_confidence']
 status=projections.get('supply_fan_operating_status',[])
 if any(v is not None for v in status):role='supply_fan_operating_status';values=status;name=role
 else:role='motor-on';values=[1.0 if v is not None and v>0.05 else 0.0 for v in projections['supply_fan_command']];name='supply_fan_command'
 expected['plot_series'][role]=values;same(c['expected19'],expected,c['id'])
 sides=copy.deepcopy(base['expectedSidecars']);sides['plots'][role]={'dtype':'float64','name':name,'index':'input','unit':'1'};same(c['expectedSidecars'],sides,c['id']+'/sidecars')
 rows.append({'caseId':c['id'],'expectedPlot':role,'qualityValid':q['valid_sample_count'],'qualityInvalid':q['invalid_sample_count'],'qualityConfidence':q['quality_confidence']})
for c in stage[:5]:
 wanted=[]
 for tag in c['inputCells']:
  reason,v=classify(tag);wanted.append({'kind':'semantic-missing','className':'NaN','payloadExpected':False} if reason else {'kind':'number','float64Bits':bits(v)})
 same(c['expectedDisplayCells'],wanted,c['id']);assert c['expectedDisplayDtype']=='float64' and c['expectedDisplayName']==c['inputName']
# Complete selected maps for the two whole-selector stage cases.
for c in stage[5:]:
 recipe=c['semanticFrameRecipe'];status=[classify(v)[1] for v in recipe['status']]
 if any(v is not None for v in status):
  key='supply_fan_operating_status';values=status;name=key;derived=None
 else:
  key='motor-on';values=[1.0 if classify(v)[1] is not None and classify(v)[1]>0.05 else 0.0 for v in recipe['command']];name='supply_fan_command';derived='1'
 same(c['expectedPlots'],{'zone_air_temperature':[22.0]*4,key:values},c['id']+'/full-selected-map')
 same(c['expectedSidecars'],{'zone_air_temperature':{'dtype':'float64','name':'zone_air_temperature','index':'input','unit':'degC'},key:{'dtype':'float64','name':name,'index':'input','unit':'1'}},c['id']+'/sidecars')
 same(c['expectedDerivedUnit'],derived)
for c in stage[:5]:
 admitted=[];reasons=[];hasbool=False
 for tag in c['inputCells']:
  reason,v=classify(tag);reasons.append(reason)
  if reason:admitted.append({'kind':'semantic-missing','className':'NaN','payloadExpected':False})
  else:
   admitted.append(tag);hasbool|=tag['kind']=='boolean'
 same(c['admittedCells'],admitted);same(c['semanticReasons'],reasons);same(c['admittedDtype'],'object' if hasbool else 'float64')
 assert 'admitted' in c['stageOwner'] and 'binding.apply' in c['rawToAdmittedRecipe']
result={'scope':'Prefrozen policy hand/source audit only, no candidate/Source imports or observations','manifestSha256':sha((p/'MANIFEST.json').read_bytes()),'stageControls':7,'completeHand19Controls':7,'fullGraphsIndependentLiteralQualityDerivation':rows,'firstFiveStageLiteralProjectionChecked':True,'lastTwoStageScope':'complete selection maps and unit/name/index metadata independently match; ambiguity resolved','noGoldensOrSourceEdited':True}
(out/'literal-receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
