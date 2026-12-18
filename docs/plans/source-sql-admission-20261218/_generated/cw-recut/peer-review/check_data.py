"""Independent saved-data check; no project helper imports or calls."""
from pathlib import Path, PurePosixPath
import copy,gzip,hashlib,json,stat
P=Path('/tmp/oba-source-sql-cw179-recut-proposal-20261218')
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
O=Path('/tmp/oba-source-sql-cw179-peer-review-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest()
def safe(root,name):
 rel=PurePosixPath(name)
 assert not rel.is_absolute() and all(x not in ('..','.')for x in rel.parts)
 path=root
 for part in rel.parts:
  path=path/part;assert not path.is_symlink(),str(path)
 assert path.is_file(),str(path)
 return path.read_bytes()
def pairs(xs):
 d={}
 for k,v in xs:
  assert k not in d,k
  d[k]=v
 return d
def load(b):return json.loads(b,object_pairs_hook=pairs)
def encoded(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def canon(b):return sha(json.dumps(load(b),sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
assert sha(safe(P,'MANIFEST.json'))=='7c5178637200b7ae724816766964f15dc53afa658076be971eea3c59705b1d31'
assert sha(safe(P,'receipt.json'))=='25a3f3f4389cacc5f98c07c23e3a5a7eaf7e8826119b2ff57e4518fe31a3a177'
manifest=load(safe(P,'MANIFEST.json'))['members']
for name,row in manifest.items():
 b=safe(P,name);assert sha(b)==row['sha256'] and len(b)==row['bytes'],name
 assert stat.S_IMODE((P/name).stat().st_mode)==row['mode'],name
physical={str(x.relative_to(P))for x in P.rglob('*')if x.is_file()}
assert physical==set(manifest)|{'MANIFEST.json'},physical^set(manifest)
receipt=load(safe(P,'receipt.json'))
prefix='packages/rust/crates/oba-rules/src/condenser_water/source/_generated/'
py='packages/python/src/open_building_analytics/condenser_water/source/_generated/'
old_i=safe(P,'before/'+prefix+'authority-index.json');new_i=safe(P,'proposed/'+prefix+'authority-index.json')
old_c=safe(P,'before/'+prefix+'contract.json');new_c=safe(P,'proposed/'+prefix+'contract.json')
for folder in ('before','proposed'):
 for name in ('contract.json','authority-index.json'):
  assert safe(P,folder+'/'+prefix+name)==safe(P,folder+'/'+py+name)
old=load(old_i);new=load(new_i);oc=load(old_c);nc=load(new_c)
assert old_i==encoded(old) and new_i==encoded(new) and old_c==encoded(oc) and new_c==encoded(nc)
assert len(old['files'])==len(new['files'])==179
om={r['path']:r for r in old['files']};nm={r['path']:r for r in new['files']}
assert len(om)==len(nm)==179 and set(om)==set(nm)
changed=[p for p in om if om[p]!=nm[p]];assert changed==['spec/rule-card.schema.json']
for name,row in om.items():
 b=safe(P,'old179/'+name)
 assert sha(b)==row['sha256'] and len(b)==row['bytes'],name
 assert b==safe(R,name),name
assert {str(x.relative_to(P/'old179'))for x in (P/'old179').rglob('*')if x.is_file()}==set(om)
raw=safe(P,'proposed-schema.json')
assert sha(raw)=='52cfd6b3bf957485e21ca10cd8723d4cde975a964d24b4dd252fa2240ebcc381' and len(raw)==491750
assert nm['spec/rule-card.schema.json']=={'path':'spec/rule-card.schema.json','sha256':sha(raw),'bytes':len(raw)}
sql='docs/plans/source-sql-admission-20261218/_generated/'
lineage={}
for lane,compressed_pin,canonical_pin in (
 ('before','68128d8be0b3fc657cc6134ce4356b71947055e232deea51422f4b65db3d4eac','2fb1e38212ea69d99fdfe5e312a523f64f680b97f80378c30b8efefb36f457b3'),
 ('proposed','117410a0b8ba6901890b4bc1b134dde8cd98245c3d48bc1536dde120d6facb08','25ca48174a28174119f32d3b2dd92f4ecbab9455c641617cbddc526776390567')):
 compressed=safe(R,sql+'schema-'+lane+'.json.gz');assert sha(compressed)==compressed_pin
 body=gzip.decompress(compressed);assert canon(body)==canonical_pin
 assert body==(safe(P,'old179/spec/rule-card.schema.json')if lane=='before'else raw)
 lineage[lane]={'compressedSha256':compressed_pin,'rawSha256':sha(body),'canonicalSha256':canonical_pin,'bytes':len(body)}
# Exact inverse on canonical serialized index/contract, preserving every other field.
inv=copy.deepcopy(new)
for row in inv['files']:
 if row['path']=='spec/rule-card.schema.json':row.clear();row.update(om['spec/rule-card.schema.json'])
assert encoded(inv)==old_i
assert oc['authorityIndexSha256']==sha(old_i) and nc['authorityIndexSha256']==sha(new_i)
inv=copy.deepcopy(nc);inv['authorityIndexSha256']=sha(old_i);assert encoded(inv)==old_c
assert nc['authorityContractVersion']==oc['authorityContractVersion']=='oba-cw3-primary-authority-v4'
consumers={'conformance/condenser_water_protocol.py','packages/python/hatch_build.py','packages/python/src/open_building_analytics/condenser_water/_compiled.py',prefix+'compiled.rs','scripts/sync_rust_package.py'}
allowed=consumers|{prefix+'authority-index.json',py+'authority-index.json',prefix+'contract.json',py+'contract.json'}
assert {r['path']for r in receipt['postimages']}==allowed and len(receipt['postimages'])==9
for row in receipt['postimages']:
 name=row['path'];before=safe(P,'before/'+name);post=safe(P,'proposed/'+name)
 assert before==safe(R,name),name
 assert sha(before)==row['before'] and sha(post)==row['proposed']
 assert len(before)==row['bytesBefore'] and len(post)==row['bytesProposed']
 if name in consumers:
  assert before.count(sha(old_c).encode())==post.count(sha(new_c).encode())==1
  assert before.replace(sha(old_c).encode(),sha(new_c).encode())==post
  assert post.replace(sha(new_c).encode(),sha(old_c).encode())==before
assert {str(x.relative_to(P/'before'))for x in (P/'before').rglob('*')if x.is_file()}==allowed
assert {str(x.relative_to(P/'proposed'))for x in (P/'proposed').rglob('*')if x.is_file()}==allowed
qualified=receipt['qualifiedFiveUnchanged'];assert len(qualified)==5
assert {r['path']for r in qualified}==set(oc['mutableQualificationFiles'])==set(nc['mutableQualificationFiles'])
qp={r['path']:r['sha256']for r in oc['qualifiedCards']};qp[oc['qualifiedMembership']['path']]=oc['qualifiedMembership']['sha256']
for row in qualified:
 b=safe(P,'qualified5/'+row['path']);assert b==safe(R,row['path'])
 assert sha(b)==row['sha256'] and len(b)==row['bytes']
 if row['path']in qp:assert sha(b)==qp[row['path']]
assert {str(x.relative_to(P/'qualified5'))for x in (P/'qualified5').rglob('*')if x.is_file()}==set(oc['mutableQualificationFiles'])
cases=[p for p in om if '/native-vectors/'in p and p.endswith('/case.json')]
assert len(cases)==21
for case in cases:
 for name in ('case.json','request.json','expected.json'):
  p=case.rsplit('/',1)[0]+'/'+name;assert om[p]==nm[p]
result={'verdict':'SOURCE_AND_SAVED_DATA_CLEAR','scope':'Unapplied metadata proposal only; no project helper imports/calls, scientific execution, builds or Root writes','manifestSha256':sha(safe(P,'MANIFEST.json')),'receiptSha256':sha(safe(P,'receipt.json')),'manifestMembers':len(manifest),'allManifestHashesSizesModesAndClosedPaths':True,'old179AllBodiesMatchCurrentRootAndOldIndex':True,'onlyAuthorityDelta':changed,'other178Unchanged':True,'schemaLineage':lineage,'mirrorsByteEqual':True,'indexContractFullByteInverse':True,'contractVersionUnchanged':nc['authorityContractVersion'],'ninePostimagesCurrentBeforeimagesAndExactInverse':True,'fiveConsumersOnlyExactContractHashReplacement':True,'qualifiedFiveUnchanged':qualified,'scientificCaseRequestExpectedTriplesUnchanged':len(cases),'productionQualificationOrAdmissionCredit':False}
(O/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
