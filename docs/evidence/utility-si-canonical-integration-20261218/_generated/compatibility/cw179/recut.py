from pathlib import Path
import hashlib,json,subprocess,shutil
from scripts.utility_si_schema import before_utility_si_schema
root=Path.cwd();out=Path('/tmp/oba-utility-si-cw-authority-recut-20261218')
sha=lambda b:hashlib.sha256(b).hexdigest()
load=lambda p:json.loads(p.read_bytes())
old_roles=json.loads(subprocess.check_output(['git','show','HEAD:spec/roles/oba-roles.json']))
roles=load(root/'spec/roles/oba-roles.json');names={'utility_si_provided_energy','utility_si_forward_power'}
assert {r['name'] for r in roles['roles'] if r['name'] in names}==names
assert {**roles,'roles':[r for r in roles['roles'] if r['name'] not in names]}==old_roles
old_schema=json.loads(subprocess.check_output(['git','show','HEAD:spec/rule-card.schema.json']))
assert before_utility_si_schema(load(root/'spec/rule-card.schema.json'))==old_schema
r=Path('packages/rust/crates/oba-rules/src/condenser_water/source/_generated')
p=Path('packages/python/src/open_building_analytics/condenser_water/source/_generated')
index_raw=(root/r/'authority-index.json').read_bytes();contract_raw=(root/r/'contract.json').read_bytes()
assert index_raw==(root/p/'authority-index.json').read_bytes() and contract_raw==(root/p/'contract.json').read_bytes()
index=json.loads(index_raw);contract=json.loads(contract_raw);old_contract_sha=sha(contract_raw)
assert old_contract_sha=='c3f5ce7c1bfb777da6b827af810cb35abbb01646890b6f2615f02ac8c52c4330'
changed=[]
for row in index['files']:
 path=root/row['path'];body=path.read_bytes();actual=sha(body)
 if actual==row['sha256']:continue
 assert row['path'] in {'spec/roles/oba-roles.json','spec/rule-card.schema.json'},row['path']
 changed.append({'path':row['path'],'before':dict(row),'afterSha256':actual,'afterBytes':len(body)})
 row.update(sha256=actual,bytes=len(body))
assert len(changed)==2 and len(index['files'])==179
new_index=(json.dumps(index,indent=2,sort_keys=True)+'\n').encode();contract['authorityIndexSha256']=sha(new_index)
new_contract=(json.dumps(contract,indent=2,sort_keys=True)+'\n').encode();new_sha=sha(new_contract)
for rel in (r,p):
 target=out/'before'/rel;target.mkdir(parents=True,exist_ok=True)
 for n in ('authority-index.json','contract.json'):shutil.copy2(root/rel/n,target/n)
 (root/rel/'authority-index.json').write_bytes(new_index);(root/rel/'contract.json').write_bytes(new_contract)
for rel in ['conformance/condenser_water_protocol.py','packages/python/src/open_building_analytics/condenser_water/_compiled.py',str(r/'compiled.rs')]:
 path=root/rel;body=path.read_text();assert body.count(old_contract_sha)==1,rel
 target=out/'before'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
 path.write_text(body.replace(old_contract_sha,new_sha))
for row in index['files']:
 body=(root/row['path']).read_bytes();assert len(body)==row['bytes'] and sha(body)==row['sha256'],row['path']
receipt={'scope':'Exact two-file shared authoring metadata recut only; no detector, card, case, membership or scientific output changed','authorityCount':179,'beforeContractSha256':old_contract_sha,'afterContractSha256':new_sha,'beforeIndexSha256':sha(index_raw),'afterIndexSha256':sha(new_index),'changedAuthorityRows':changed,'oldRolesExactlyPreserved':True,'foreignSchemaExactInverse':True,'mirrorBytesExact':True,'runtimeOrScientificCalls':0,'currentPublicArtifactOrReportQualification':False}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
