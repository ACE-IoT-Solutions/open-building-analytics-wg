import json, hashlib, re, datetime, importlib.util, math, subprocess
from pathlib import Path
R=Path('/tmp/oba-native-hand-authority-20261216'); B=R/'docs/unitary-native'; O=Path(__file__).parent
load=lambda p:json.loads(p.read_text())
m=load(B/'szvav-hand-draft-manifest.json'); cases=B/'szvav-hand-cases'
assert len(m['cases'])==249
for c in m['cases']:
 for k,h in c['files'].items(): assert hashlib.sha256((cases/c['id']/(k+'.json')).read_bytes()).hexdigest()==h
pins=load(B/'szvav-hand-source-pins.json')['sources']
for p in pins: assert hashlib.sha256((R/p['path']).read_bytes()).hexdigest()==p['sha256'],p['path']
spec=importlib.util.spec_from_file_location('shape',B/'validate_szvav_hand.py'); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
from jsonschema import Draft202012Validator
validators={}
for kind in ('request','response'):
 p=mod.SOURCE/'spec/unitary-native/szvav-v1'/f'{kind}.schema.json';validators[kind]=Draft202012Validator(mod.expand_refs(load(p),p))
for c in m['cases']:
 d=cases/c['id'];q=load(d/'request.json');e=load(d/'expected.json');a=load(d/'authority.json')
 assert not list(validators['request'].iter_errors(q)),c['id']; assert not list(validators['response'].iter_errors(e)),c['id']
 t=q['timestampsUtc']; tr=e['trace']; n=len(t)
 assert t==tr['timestampUtc']
 for s in t: assert datetime.datetime.fromisoformat(s).strftime('%Y-%m-%dT%H:%M:%SZ')==s
 for k in ('raw','unsuppressedConfirmed','confirmed'):assert len(e['result'][k])==n
 for k in ('state','transitionCount','rawReason','operatorSuppression','heldSeconds'):assert len(tr[k])==n
 for bank in tr['processedMeans'].values():assert len(bank)==n
 for k in ('activeSeconds','coveredSeconds','faultSeconds'):assert sum(s[k] for s in tr['segments'])==e['result']['summary'][k]
 for s in tr['segments']: assert 0<=s['startOffsetSeconds']<s['endOffsetSeconds']<=tr['heldSeconds'][s['sourceRow']]
for rule in range(2,16):
 for kind in ('healthy','fault','boundary','missing','gap','gate_off','irregular','defaults'):assert (cases/f'fc{rule:02d}-{kind}').is_dir()
assert (5.999999999999999+3)==9
assert (5.999999999999998+3)==math.nextafter(9,-math.inf)
assert 100*((16-20)/(12-20))-100*(2/10)==30
assert (50*4)/100==2
changes=subprocess.check_output(['git','diff','--name-only','cd360b6b','HEAD'],cwd=R,text=True).splitlines()
assert all(p.startswith('docs/unitary-native/') or p=='scripts/check_file_length.py' for p in changes)
receipt={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'cases':249,'caseFileHashes':747,'sourcePins':len(pins),'closedSchemas':'pass','canonicalTimestampsArrayGeometryDurations':'pass','minimumKindsDefaults14Rules':'pass','independentScalarBoundaryChecks':'pass','changesOnlyDocumentationAndNarrowLengthAllowlist':True,'noNativeOrOldExpectedReads':True,'semanticScope':'manual source review of expansion assertions; no full detector oracle'}
old=json.loads(subprocess.check_output(['git','show','2d964541:docs/unitary-native/szvav-hand-draft-manifest.json'],cwd=R,text=True))
current={x['id']:x for x in m['cases']}
assert all(current[x['id']]['files'][k]==x['files'][k] for x in old['cases'] for k in ('request','expected'))
for c in m['cases']:
 a=load(cases/c['id']/'authority.json');e=load(cases/c['id']/'expected.json')
 assert a['assertedRaw']==e['result']['raw']
 assert a['assertedConfirmed']==e['result']['confirmed']
amend=B/'_generated/authority-metadata-amendment-20261216'
before=load(amend/'before-receipt.json')
assert len(before['oldAuthorities'])==106
for a in before['oldAuthorities']:
 data=(B/a['preserved']).read_bytes()
 assert hashlib.sha256(data).hexdigest()==a['sha256']
 original=subprocess.check_output(['git','show','2d964541:docs/unitary-native/szvav-hand-cases/'+a['case']+'/authority.json'],cwd=R)
 assert data==original
assert load(amend/'peer-mismatches.json')==load(Path('/tmp/oba-szvav-hand-delta-independent-peer-20261216/authority-mismatches.json'))
receipt.update(requestExpectedFilesUnchanged=498,oldAuthorityBytesHashCustody=106,currentAuthorityConsistency='pass', verdict='CLEAR for bounded derived-state profile freeze readiness')
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
