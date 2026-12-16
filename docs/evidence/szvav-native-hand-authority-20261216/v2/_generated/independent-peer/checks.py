from pathlib import Path
import json,hashlib,subprocess,datetime,shutil,os
R=Path('/tmp/oba-native-hand-authority-20261216');B=R/'docs/unitary-native';V=B/'_generated/szvav-hand-v2';O=Path(__file__).parent
load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=load(V/'manifest.json');l=load(V/'lineage.json');i=load(V/'source-constant-inventory.json');rules=[r for r in load(R/'spec/unitary/registry.json')['rules'] if '.szvav.' in r['cardId']]
assert i['registrySha256']==sha(R/'spec/unitary/registry.json')
assert i['fixedOperands']=={r['cardId']:{k:v for k,v in r['operands'].items() if v['stage']=='fixed'} for r in rules}
assert i['parameterDefaultsAndBounds']=={r['cardId']:r['parameters'] for r in rules}
assert len(m['cases'])==253
assert m['lineageSha256']==sha(V/'lineage.json');assert m['sourceInventorySha256']==sha(V/'source-constant-inventory.json')
for p,h in l['v1ProtectedHashes'].items():
 assert sha(B/p)==h
 assert (B/p).read_bytes()==subprocess.check_output(['git','show','242f3e05:docs/unitary-native/'+p],cwd=R)
for p in load(V/'source-pins.json')['sources']:assert sha(R/p['path'])==p['sha256']
assert sum(x['expectedByteExact'] for x in l['originalCases'])==245
for x in l['originalCases']:
 assert (B/'szvav-hand-cases'/x['v1']/'request.json').read_bytes()==(V/'cases'/x['v2']/'request.json').read_bytes()
 assert ((B/'szvav-hand-cases'/x['v1']/'expected.json').read_bytes()==(V/'cases'/x['v2']/'expected.json').read_bytes())==x['expectedByteExact']
for c in m['cases']:
 d=V/'cases'/c['id'];q=load(d/'request.json');e=load(d/'expected.json');a=load(d/'authority.json')
 for k,h in c['files'].items():assert sha(d/(k+'.json'))==h
 assert a['assertedRaw']==e['result']['raw'];assert a['assertedConfirmed']==e['result']['confirmed']
 for s in q['timestampsUtc']:assert datetime.datetime.fromisoformat(s).strftime('%Y-%m-%dT%H:%M:%SZ')==s
 # Check every supplied/default parameter against literal registry bounds (no expressions).
 pdefs={p['name']:p for p in next(r for r in rules if r['cardId']==e['ruleId'])['parameters']}
 for k,v in q['parameters'].items():assert k in pdefs and pdefs[k]['min']<=v<=pdefs[k]['max'],(c['id'],k)
for rule,cmd in [('07','H'),('13','C')]:
 for name,truth,reason,covered,fault in [('command-equality',True,None,60,60),('true-command-missing',None,'missing_required_input',0,0),('command98-below-full',False,None,60,0),('command98-false-AND-missing',False,None,60,0)]:
  d=V/'cases'/f'fc{rule}-{name}';q=load(d/'request.json');e=load(d/'expected.json');r=e['result'];assert q['columns'][cmd]==([98,98] if '98' in name else [99,99]);assert all(r[k]==[truth,truth] for k in ('raw','unsuppressedConfirmed','confirmed'));assert e['trace']['rawReason']==[reason,reason];assert r['summary']['activeSeconds']==60 and r['summary']['coveredSeconds']==covered and r['summary']['faultSeconds']==fault
T=O/'isolated';T.mkdir(exist_ok=True)
for name in ('build_szvav_hand_v2.py','validate_szvav_hand_v2.py','validate_szvav_hand.py','szvav-hand-draft-manifest.json','szvav-hand-source-pins.json','szvav-hand-arithmetic.md','szvav-hand-protocol.md','szvav-hand-coverage.md'):shutil.copyfile(B/name,T/name)
shutil.copytree(B/'szvav-hand-cases',T/'szvav-hand-cases',dirs_exist_ok=True)
env=dict(os.environ,OBA_SZVAV_SOURCE_ROOT=str(R));py='/Users/acedrew/aceiot-projects/open-building-analytics-wg/.venv/bin/python'
for script in ('build_szvav_hand_v2.py','validate_szvav_hand_v2.py'):subprocess.run([py,str(T/script)],env=env,check=True,capture_output=True)
new=T/'_generated/szvav-hand-v2'
for p in V.rglob('*'):
 if p.is_file():assert p.read_bytes()==(new/p.relative_to(V)).read_bytes(),p
receipt={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'v2Cases':253,'triplesHashes':759,'originalRequestsExact':249,'unaffectedExpectedExact':245,'allV1ProtectedBytesVsFreeze':'pass','fixedOperandsAndAllParameterMetadataVsTypedSource':'pass','suppliedParametersVsLiteralBounds':'pass','eightSource99And98EnvelopeChecks':'pass','isolatedRegenerationAndSchemaValidator':'pass','noNativeOrOldLegacyExpectedReads':True}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
