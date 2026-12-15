"""Hash complete package payloads, source stability and exact rich VPACC captures."""
from pathlib import Path
import gzip
import hashlib
import json
import re
import sys
import tarfile
import tomllib

import jsonschema
from referencing import Registry, Resource

O=Path('/tmp/oba-vpacc-rust-package-proof-20261215');S=O/'snapshot';R=Path('/tmp/oba-vpacc-native-production-20261215');sys.path.insert(0,str(S))
from conformance.provenance import corpus_digest
from conformance.vpacc import compare

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
source_records=load(O/'_generated/input-snapshot.json')
drift=[e['path'] for e in source_records if not (R/e['path']).is_file() or sha(R/e['path'])!=e['sha256']]
assert not drift,drift
workspace=tomllib.loads((S/'Cargo.toml').read_text())['workspace']['package']
locks=tomllib.loads((S/'Cargo.lock').read_text())['package'];lockindex={(p['name'],p['version']):p for p in locks}
inventories={}
for crate,extracted in [('oba-rules',O/'extracted-core/oba-rules-0.1.0'),('oba-cli',O/'extracted-cli/oba-cli-0.1.0')]:
 source=S/'packages/rust/crates'/crate
 archive=O/f'target/package/{crate}-0.1.0.crate'
 records=[]
 with tarfile.open(archive) as tar:
  for member in tar:
   if not member.isfile():continue
   path=Path(member.name).relative_to(crate+'-0.1.0');raw=tar.extractfile(member).read();actual=extracted/path
   assert raw==actual.read_bytes(),str(path)
   record={'path':str(path),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
   if str(path)=='Cargo.toml.orig':expected=source/'Cargo.toml'
   elif str(path) in ['Cargo.toml','Cargo.lock']:expected=None
   else:expected=source/path
   if expected:
    assert expected.is_file() and raw==expected.read_bytes(),(crate,str(path))
    record['sourcePath']=str(expected.relative_to(S));record['sourceExact']=True
   else:record['cargoGenerated']=True
   records.append(record)
 original=tomllib.loads((source/'Cargo.toml').read_text());normalized=tomllib.loads((extracted/'Cargo.toml').read_text())
 for key,value in original['package'].items():
  if isinstance(value,dict) and value.get('workspace') is True:value=workspace[key]
  assert normalized['package'][key]==value,(crate,key)
 for group in ['dependencies','build-dependencies']:
  for name,value in original.get(group,{}).items():
   if isinstance(value,str):value={'version':value}
   for key,v in value.items():
    if key!='path':assert normalized[group][name][key]==v,(crate,group,name,key)
 package_lock=tomllib.loads((extracted/'Cargo.lock').read_text())['package']
 for package in package_lock:
  before=lockindex[(package['name'],package['version'])]
  assert all(before.get(k)==v for k,v in package.items() if k!='dependencies'),package['name']
  assert set(package.get('dependencies',[]))<=set(before.get('dependencies',[])),package['name']
 inventories[crate]={'archiveSha256':sha(archive),'members':len(records),'allAuthoredBytesSourceExact':True,'cargoGeneratedManifestAndLockResolvedAgainstSource':True,'records':records}
 (O/f'_generated/{crate}-payload-inventory.json').write_text(json.dumps(inventories[crate],indent=2)+'\n')
actual=[json.loads(s) for s in (O/'extracted-core/actual.jsonl').read_text().splitlines()]
assert len(actual)==2811 and len(actual[0])==110
counts={prefix:sum(r['ruleId'].startswith(prefix) for r in actual[1:]) for prefix in ['vpacc.','openfdd.econ-','apar.','aircx.']}
assert counts=={'vpacc.':73,'openfdd.econ-':355,'apar.':351,'aircx.':454}
metadata=actual[0];native={lang:sum(c['implementations'][lang]['status'] in ['implemented','verified'] for c in metadata) for lang in ['python','rust']};assert native=={'python':91,'rust':91}
resources=[(p.name,Resource.from_contents(load(p))) for p in (S/'spec').glob('*vpacc*.schema.json')]
validator=jsonschema.Draft202012Validator(load(S/'spec/vpacc-native-result.schema.json'),registry=Registry().with_resources(resources))
vp=[r for r in actual[1:] if r['ruleId'].startswith('vpacc.')]
supp=[json.loads(s) for s in (O/'supplement-first-actual.jsonl').read_text().splitlines()]
assert len(vp)==73 and len(supp)==12
for row in vp+supp:assert not list(validator.iter_errors(row['output'])),row['caseId']
for name in ['actual.jsonl','requests.jsonl']:
 p=O/'extracted-core'/name;(O/'_generated'/('core-'+name+'.gz')).write_bytes(gzip.compress(p.read_bytes(),mtime=0))
cli=load(O/'installed-acceptance/receipt.json');assert cli['allExternalFixtureNativeCases']==2810 and cli['catalogAndDescriptionsExact']==110
receipt={'scope':'Fresh packaged public APIs only; no math or capability edits','sourceCommitAtSnapshot':'852a3a98949d4cc8cc08b5e4cb0066ede2ce0ad1','sourceSnapshotFiles':len(source_records),'sourceDrift':drift,'snapshotRustDigest':corpus_digest(S,'rust'),'sharedRustDigest':corpus_digest(R,'rust'),'catalogCards':110,'nativeCounts':native,'coreCases':2810,'coreFamilyCounts':counts,'supplementalCoreCases':12,'supplementalCliCases':load(O/'_generated/supplement-cli-receipt.json')['passed'],'vpaccActualSchemasValidated':85,'coreFullActualSha256':sha(O/'extracted-core/actual.jsonl'),'coreRequestsSha256':sha(O/'extracted-core/requests.jsonl'),'installedCliSha256':sha(O/'installed/bin/oba-cli'),'payloads':{name:{k:v for k,v in data.items() if k!='records'} for name,data in inventories.items()}}
assert receipt['snapshotRustDigest']==receipt['sharedRustDigest']
(O/'_generated/final-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
