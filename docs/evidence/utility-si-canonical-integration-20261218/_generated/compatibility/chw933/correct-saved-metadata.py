from pathlib import Path
import json,hashlib,shutil
root=Path.cwd();out=Path('/tmp/oba-utility-si-chw-authority-recut-20261218');sha=lambda b:hashlib.sha256(b).hexdigest()
r=Path('packages/rust/crates/oba-rules/src/chilled_water/source/_generated');p=Path('packages/python/src/open_building_analytics/chilled_water/source/_generated')
old_index_raw=(out/'before'/r/'authority-index.json').read_bytes();old_contract_raw=(out/'before'/r/'contract.json').read_bytes();old_index=json.loads(old_index_raw);old_contract=json.loads(old_contract_raw)
intermediate_index=(root/r/'authority-index.json').read_bytes();intermediate_contract=(root/r/'contract.json').read_bytes();intermediate_sha=sha(intermediate_contract);desired=json.loads(old_index_raw)
for row in desired['files']:
 if row['path']=='spec/roles/oba-roles.json':row['sha256']=sha((root/row['path']).read_bytes())
for row in desired['files']:assert sha((root/row['path']).read_bytes())==row['sha256'],row['path']
expected_intermediate=json.loads(json.dumps(desired));next(row for row in expected_intermediate['files'] if row['path']=='spec/roles/oba-roles.json')['bytes']=(root/'spec/roles/oba-roles.json').stat().st_size
assert json.loads(intermediate_index)==expected_intermediate
assert json.loads(intermediate_contract)=={**old_contract,'authorityIndexSha256':sha(intermediate_index)}
new_index=(json.dumps(desired,indent=2,sort_keys=True)+'\n').encode();new_contract=(json.dumps({**old_contract,'authorityIndexSha256':sha(new_index)},indent=2,sort_keys=True)+'\n').encode();new_sha=sha(new_contract)
for rel in (r,p):
 target=out/'intermediate-first'/rel;target.mkdir(parents=True,exist_ok=True)
 for n in ('authority-index.json','contract.json'):shutil.copy2(root/rel/n,target/n)
 (root/rel/'authority-index.json').write_bytes(new_index);(root/rel/'contract.json').write_bytes(new_contract)
for rel in ['scripts/chilled_water/authority_v6.py','packages/python/src/open_building_analytics/chilled_water/gate.py','packages/rust/crates/oba-rules/src/chilled_water/gate.rs','scripts/sync_rust_package.py']:
 path=root/rel;body=path.read_text();assert body.count(intermediate_sha)==1,rel
 target=out/'intermediate-first'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
 body=body.replace(intermediate_sha,new_sha)
 if rel=='scripts/chilled_water/authority_v6.py':assert body.count(sha(intermediate_index))==1;body=body.replace(sha(intermediate_index),sha(new_index))
 path.write_text(body)
changes=[(a,b) for a,b in zip(old_index['files'],desired['files'],strict=True) if a!=b];assert len(changes)==1 and set(changes[0][0])==set(changes[0][1])=={'path','sha256'}
receipt={'scope':'Exact one-row CHW shared role metadata recut, original index schema retained; no detector/card/vector/membership changed','authorityCount':933,'beforeContractSha256':sha(old_contract_raw),'afterContractSha256':new_sha,'beforeIndexSha256':sha(old_index_raw),'afterIndexSha256':sha(new_index),'changedAuthorityRows':[{'before':a,'after':b} for a,b in changes],'unchangedAuthorityRows':932,'contractOnlyIndexHashChanged':True,'nativeMirrorsExact':True,'metadataCheckerFirstFailure':'Assumed optional bytes key on all rows; first script/intermediate metadata preserved, corrected from exact original index shape. No scientific rerun.','sourceOrScientificCalls':0,'freshArtifactOrReportQualification':False}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
