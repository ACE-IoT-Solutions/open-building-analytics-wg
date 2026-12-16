import hashlib,json,pathlib,tarfile
root=pathlib.Path('/tmp/oba-oa1-contract-draft-20261216');draft=root/'docs/evidence/oa1-canonical-contract-draft-20261216'
archive=root/'docs/evidence/oa1-private-rust-verification-20261216/_generated/first-proof.tar.gz'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='43ee2ead035e02bd6d7673e7c2845b467b7e3b8439d8342f1f47526fcd504c34'
with tarfile.open(archive,'r:gz') as tar:
 bodies={m.name:json.load(tar.extractfile(m)) for m in tar if m.name.startswith(('actual/','final-actual/')) and m.name.endswith('.json')}
print('namespaces',sorted(set(k.split('/')[0] for k in bodies)))
counts={}
for prefix in sorted(set(k.split('/')[0] for k in bodies)):
 n=0
 for record in json.loads((draft/'_generated/all-bound-index.json').read_text())['cases']:
  case=record['id'];expected=json.loads((draft/'_generated/all-bound'/case/'expected.json').read_bytes());actual=bodies[f'{prefix}/{case}.json'];assert actual==expected,(prefix,case);n+=1
 errors=0
 for packet in ['branch-controls','null-threshold-controls']:
  for case in json.loads((draft/packet/'_generated/hand.json').read_bytes())['cases']:
   actual=bodies[f"{prefix}/{case['id']}.json"];expected=case['expected']
   if 'sqlState' in expected:
    assert set(actual)=={'code','path','message','sqlstate'} and actual['code']=='source_execution_error' and actual['path']=='' and actual['sqlstate']==expected['sqlState'] and isinstance(actual['message'],str) and actual['message'],case['id'];errors+=1
   else:
    assert actual=={'profileId':'openfdd-minimum-oa-postgres-16b34032-v1','equipmentId':'OA-HAND','aggregate':expected},case['id']
   n+=1
 counts[prefix]={'exactScientificBodies':n,'sourceErrorBodies':errors}
assert counts and all(c=={'exactScientificBodies':101,'sourceErrorBodies':12} for c in counts.values())
out=root.parent/'oba-oa1-root-rust-review-20261216/saved-bodies-receipt.json'
out.write_text(json.dumps({'scope':'Independent saved-body comparison with frozen hand expectations; no evaluator replay','groups':counts,'note':'Error message content is native explanatory text, exact source SQLSTATE/code/path checked'},indent=2)+'\n');print(out.read_text())
