import hashlib,io,json,struct,subprocess,sys,tarfile,zipfile
from collections import Counter
from pathlib import Path
ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');AUTHOR=Path('/tmp/oba-oa1-contract-draft-20261216');PACKET=AUTHOR/'docs/evidence/chw1-registered-positive-sdk-20261217/_generated';OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT))
from scripts.minimum_oa.validate import validator

def sha(b):return hashlib.sha256(b).hexdigest()
def exact(a,b):
 if type(a)!=type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(exact(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b,strict=True))
 if isinstance(a,float):return struct.pack('>d',a)==struct.pack('>d',b)
 return a==b
archive=PACKET/'proof.tar.gz';assert sha(archive.read_bytes())=='6cc2d0d2b1f0f42722d73bfe9871def862b8fca2b83253a42655a37a4799dbb3'
ledger=json.loads((PACKET/'portable-members.json').read_bytes());data={}
with tarfile.open(archive) as t:
 members=t.getmembers();assert len(members)==len(ledger)==3161
 for m,e in zip(members,ledger,strict=True):
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts and m.name not in data and m.name==e['path']
  b=t.extractfile(m).read();assert len(b)==e['bytes'] and sha(b)==e['sha256'];data[m.name]=b
frozen='docs/evidence/chw1-registered-positive-plan-20261217/_generated/public-comparison-registry.json'
assert data['frozen-plan/_generated/public-comparison-registry.json']==subprocess.check_output(['git','show','c9910758:'+frozen],cwd=ROOT)
cases=json.loads(data['frozen-plan/_generated/public-comparison-registry.json'])['cases'];assert len(cases)==100 and len({(c['scope'],c['id']) for c in cases})==100
modes=Counter(c['comparison'] for c in cases);assert modes=={'full-envelope':67,'diagnostic-code-path':26,'aggregate-source-projection':5,'acceptance-only':2},modes
response=validator('chw-low-delta/v1/response.schema.json',ROOT);diagnostic=validator('chw-low-delta/v1/diagnostic.schema.json',ROOT)
for case in cases:
 for kind in ['request','expected']:
  ref=case[kind];b=data['frozen-data/'+ref['path']];assert sha(b)==ref['sha256'];assert b==(ROOT/ref['path']).read_bytes()
 wanted=json.loads(data['frozen-data/'+case['expected']['path']])
 for language in ['python','rust']:
  actual=json.loads(data[f'{language}-public-actual/{case["scope"]}/{case["id"]}.json']);(diagnostic if 'error' in actual else response).validate(actual)
  assert actual['profileId']=='openfdd-chw-low-dt-postgres-16b34032-v1'
  mode=case['comparison']
  if mode=='full-envelope':assert exact(actual,wanted if case['scope']=='source66' else wanted['fullExpected']),case
  elif mode=='diagnostic-code-path':assert exact({k:actual['error'][k] for k in ['code','path']},wanted['error']) and actual['error']['message'],case
  elif mode=='aggregate-source-projection':
   slug=wanted['sourceOracleProjection']['originalCaseId'];source=ROOT/'docs/evidence/chw1-private-native-20261216/_generated/source-observations'/slug/'actual-original-source.json';rows=json.loads(source.read_bytes())['rows'];assert len(rows)==1 and exact(actual['aggregate'],rows[0]),case
  else:assert 'error' not in actual,case
contract=json.loads((ROOT/'packages/python/src/open_building_analytics/chilled_water/source/_generated/contract.json').read_bytes());authority=json.loads((ROOT/'packages/python/src/open_building_analytics/chilled_water/source/_generated/authority-index.json').read_bytes())['files'];assert len(authority)==933
wheel='python-artifacts/wheel/open_building_analytics-0.1.0-py3-none-any.whl';sdist='python-artifacts/sdist/open_building_analytics-0.1.0.tar.gz';crate='rust-artifacts/oba-rules-0.1.0.crate'
with zipfile.ZipFile(io.BytesIO(data[wheel])) as z,tarfile.open(fileobj=io.BytesIO(data[sdist])) as st,tarfile.open(fileobj=io.BytesIO(data[crate])) as ct:
 for item in authority:
  name=item['path'];expected=item['sha256'];assert sha((ROOT/name).read_bytes())==expected
  assert sha(z.read('open_building_analytics/chilled_water/bundle/'+name))==expected
  assert sha(st.extractfile('open_building_analytics-0.1.0/bundled-chilled-water/'+name).read())==expected
  assert sha(ct.extractfile('oba-rules-0.1.0/bundle/'+name).read())==expected
  assert sha(data['installed/open_building_analytics/chilled_water/bundle/'+name])==expected
 for name in contract['mutableQualificationFiles']:
  b=data['positive-physical/'+name];assert z.read('open_building_analytics/chilled_water/bundle/'+name)==b;assert ct.extractfile('oba-rules-0.1.0/bundle/'+name).read()==b
  assert b==(ROOT/'docs/evidence/chw1-registered-sdk-recut-20261217/_generated/qualified-postimages'/name).read_bytes()
  assert data['installed/open_building_analytics/chilled_water/bundle/'+name]==b
 normal=[n for n in z.namelist() if n.endswith('.py') and '/bundle/' not in n and n.startswith(('open_building_analytics/','open_building_analytics_wg/'))];assert len(normal)==191
 for name in normal:assert data['installed/'+name]==z.read(name)
primitive=json.loads(data['frozen-data/conversion-hand.json'])['records'];assert len(primitive)==12
for c in primitive:
 for lang,name in [('python','python-primitive-actual/'+c['id']+'.json'),('rust','rust-primitive-actual/conversion12/'+c['id']+'.json')]:
  a=json.loads(data[name])
  if c['expectedError']:
   e=a if lang=='python' else a['error'];assert e['code']==c['expectedError'] and e['path']=='/original-cell'
  else:assert a['sourceBinary64Hex']==c['expectedSourceBinary64Hex']
receipt={'source':'4b4c0e16','plan':'c9910758','archiveSha256':sha(archive.read_bytes()),'safeRegularMembersReread':len(data),'publicFullBodiesReviewed':200,'comparisonModesPerLanguage':dict(modes),'responseSchemasValidated':200,'immutableSourcePlusThreePackagesPlusInstalled':933*5,'normalInstalledImportableSources':191,'primitiveComparisons':24,'noEvaluatorRerun':True,'liveMetadataPromoted':False}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
