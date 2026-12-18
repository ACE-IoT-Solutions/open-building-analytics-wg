"""Metadata-only CW179 proposal; does not apply source/card/schema changes."""
from pathlib import Path
import gzip,hashlib,json
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
out=Path('/tmp/oba-source-sql-cw179-recut-proposal-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest()
encoded=lambda v:(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
rust='packages/rust/crates/oba-rules/src/condenser_water/source/_generated/'
python='packages/python/src/open_building_analytics/condenser_water/source/_generated/'
old_contract=(root/rust/'contract.json').read_bytes();old_index=(root/rust/'authority-index.json').read_bytes()
assert sha(old_contract)=='7fc16b54b54dc03ceade0b608e0e6123accaaa4005a5800c9f175904f9378afc'
assert (root/python/'contract.json').read_bytes()==old_contract
assert (root/python/'authority-index.json').read_bytes()==old_index
contract=json.loads(old_contract);index=json.loads(old_index)
assert old_contract==encoded(contract) and old_index==encoded(index)
assert sha(old_index)==contract['authorityIndexSha256'] and contract['authorityCount']==179
assert len(index['files'])==179 and len({r['path'] for r in index['files']})==179
for row in index['files']:
 path=root/row['path'];body=path.read_bytes()
 assert not path.is_symlink() and sha(body)==row['sha256'] and len(body)==row['bytes'],row['path']
 target=out/'old179'/row['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
compressed=(root/'docs/plans/source-sql-admission-20261218/_generated/schema-proposed.json.gz').read_bytes()
assert sha(compressed)=='117410a0b8ba6901890b4bc1b134dde8cd98245c3d48bc1536dde120d6facb08'
raw=gzip.decompress(compressed)
canonical=json.dumps(json.loads(raw),sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
assert sha(canonical)=='25ca48174a28174119f32d3b2dd92f4ecbab9455c641617cbddc526776390567'

old_rows={r['path']:dict(r) for r in index['files']}
for row in index['files']:
 if row['path']=='spec/rule-card.schema.json':row.update(bytes=len(raw),sha256=sha(raw))
changed=[r['path'] for r in index['files'] if r!=old_rows[r['path']]];assert changed==['spec/rule-card.schema.json']
new_index=encoded(index);contract['authorityIndexSha256']=sha(new_index);new_contract=encoded(contract)
post={rust+'authority-index.json':new_index,python+'authority-index.json':new_index,rust+'contract.json':new_contract,python+'contract.json':new_contract}
for name in ['conformance/condenser_water_protocol.py','packages/python/hatch_build.py','packages/python/src/open_building_analytics/condenser_water/_compiled.py',rust+'compiled.rs','scripts/sync_rust_package.py']:
 body=(root/name).read_bytes();assert body.count(sha(old_contract).encode())==1
 post[name]=body.replace(sha(old_contract).encode(),sha(new_contract).encode())
rows=[]
for name,body in post.items():
 before=(root/name).read_bytes()
 for lane,data in [('before',before),('proposed',body)]:
  target=out/lane/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 rows.append({'path':name,'before':sha(before),'proposed':sha(body),'bytesBefore':len(before),'bytesProposed':len(body)})
qualified=[]
assert len(contract['mutableQualificationFiles'])==5
expected_qualified={row['path']:row['sha256'] for row in contract['qualifiedCards']}
expected_qualified[contract['qualifiedMembership']['path']]=contract['qualifiedMembership']['sha256']
for name in contract['mutableQualificationFiles']:
    body=(root/name).read_bytes()
    if name in expected_qualified:assert sha(body)==expected_qualified[name]
    target=out/'qualified5'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
    qualified.append({'path':name,'bytes':len(body),'sha256':sha(body)})
(out/'proposed-schema.json').write_bytes(raw)
receipt={'status':'UNAPPLIED_METADATA_PROPOSAL','authorityCount':179,'preservedOldAuthorityMembers':179,'unchangedAuthorityMembers':178,'changedAuthorityPaths':changed,'oldContractSha256':sha(old_contract),'proposedContractSha256':sha(new_contract),'oldIndexSha256':sha(old_index),'proposedIndexSha256':sha(new_index),'proposedSchemaRawSha256':sha(raw),'proposedSchemaBytes':len(raw),'postimages':rows,'qualifiedFiveUnchanged':qualified,'scientificCalls':0,'canonicalApplication':False}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='postimages'}))
