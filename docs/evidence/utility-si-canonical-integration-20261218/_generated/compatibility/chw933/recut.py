from pathlib import Path
import json,hashlib,shutil
root=Path.cwd();out=Path('/tmp/oba-utility-si-chw-authority-recut-20261218');sha=lambda b:hashlib.sha256(b).hexdigest()
r=Path('packages/rust/crates/oba-rules/src/chilled_water/source/_generated');p=Path('packages/python/src/open_building_analytics/chilled_water/source/_generated')
index_raw=(root/r/'authority-index.json').read_bytes();contract_raw=(root/r/'contract.json').read_bytes()
assert index_raw==(root/p/'authority-index.json').read_bytes() and contract_raw==(root/p/'contract.json').read_bytes()
old_contract=sha(contract_raw);old_index=sha(index_raw)
assert old_contract=='aa13ed16f30428876a5c1e34401244f9c4e0080191f5cddcd3a47436f743bc85'
index=json.loads(index_raw);contract=json.loads(contract_raw);changed=[]
for row in index['files']:
 body=(root/row['path']).read_bytes()
 if sha(body)!=row['sha256']:
  assert row['path']=='spec/roles/oba-roles.json'
  changed.append({'path':row['path'],'before':dict(row),'afterSha256':sha(body),'afterBytes':len(body)})
  row.update(bytes=len(body),sha256=sha(body))
assert len(changed)==1 and len(index['files'])==933
new_index=(json.dumps(index,indent=2,sort_keys=True)+'\n').encode();contract['authorityIndexSha256']=sha(new_index)
new_contract=(json.dumps(contract,indent=2,sort_keys=True)+'\n').encode();new_sha=sha(new_contract)
for rel in (r,p):
 target=out/'before'/rel;target.mkdir(parents=True,exist_ok=True)
 for n in ('authority-index.json','contract.json'):shutil.copy2(root/rel/n,target/n)
 (root/rel/'authority-index.json').write_bytes(new_index);(root/rel/'contract.json').write_bytes(new_contract)
for rel in ['scripts/chilled_water/authority_v6.py','packages/python/src/open_building_analytics/chilled_water/gate.py','packages/rust/crates/oba-rules/src/chilled_water/gate.rs','scripts/sync_rust_package.py']:
 path=root/rel;body=path.read_text();assert body.count(old_contract)==1,rel
 target=out/'before'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
 body=body.replace(old_contract,new_sha)
 if rel=='scripts/chilled_water/authority_v6.py':assert body.count(old_index)==1;body=body.replace(old_index,sha(new_index))
 path.write_text(body)
for row in index['files']:
 body=(root/row['path']).read_bytes();assert sha(body)==row['sha256'] and len(body)==row['bytes']
receipt={'scope':'Exact one-row CHW shared role metadata recut; no detector, card, vector, membership or scientific output changed','authorityCount':933,'beforeContractSha256':old_contract,'afterContractSha256':new_sha,'beforeIndexSha256':old_index,'afterIndexSha256':sha(new_index),'changedAuthorityRows':changed,'unchangedAuthorityRows':932,'contractOnlyIndexHashChanged':True,'nativeMirrorsExact':True,'sourceOrScientificCalls':0,'freshArtifactOrReportQualification':False}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
