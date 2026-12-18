import hashlib,json
from pathlib import Path
p=Path('/tmp/oba-sensor-spike-history-native-tests-precall-20261218')
c=Path('/tmp/oba-sensor-spike-history-verification-precall-20261218')
h=lambda b:hashlib.sha256(b).hexdigest()
raw=(p/'launch-before.json').read_bytes();assert h(raw)=='776b9c76aacd394e17343fdd16c1047aed303ffc25719ad3b388bb6d106ca145'
v=json.loads(raw);assert h((p/'run_reviewed.py').read_bytes())=='ccc172496a25fa267fec6e11f441688457a262a8603cfc5206123fedff247a0d'
for name,sha in v['pins'].items():assert h((p/name).read_bytes())==sha,name
assert len(v['steps'])==1
step=v['steps'][0];assert step['argv'][1:]==['--exact',step['testName'],'--nocapture','--test-threads=1']
assert step['testName'].endswith('spike_history_controls::eight_frozen_preparation_results_with_complete_raw_capture')
assert len(step['expectedCasePhases'])==24
assert not (p/'first').exists()
binaries=json.loads((p/'binary-runtime.json').read_bytes())
for key in ['emitted','executionCopy']:
 r=binaries[key];a=Path(r['path']);assert not a.is_symlink()
 assert h(a.read_bytes())==r['sha256']=='8f7800d306ccdf4bd44cffbb187de8fc2f5bf49e736f09e329d15ceff39b96be'
 assert a.stat().st_size==r['bytes']==23405128
 assert a.stat().st_mode&0o777==r['mode']==0o755
compiles={}
for phase,expected in [('lib-check','58eb03097b68f46777dafe6ffbbfccd54ac8b3b68fe7bfbfa1918bc9cd36ada1'),('test-no-run','8d4d908695022cb5d6137c4ba33607ad6f3b77236954adbd237b12a852f6cc27')]:
 d=c/phase/'first';assert json.loads((d/'exit.json').read_bytes())=={'exitCode':0}
 assert all(json.loads((d/'post-custody.json').read_bytes()).values())
 raw=(d/'stdout').read_bytes();assert h(raw)==expected
 rows=[json.loads(line) for line in raw.splitlines() if line.startswith(b'{')]
 assert not [x for x in rows if x.get('reason')=='compiler-message' and x['message']['level']=='error']
 assert rows[-1]['reason']=='build-finished' and rows[-1]['success']
 compiles[phase]={'stdoutSha':h(raw),'messages':len(rows),'success':True}
receipt={'status':'CLEAR','compiles':compiles,'binarySha':binaries['executionCopy']['sha256'],'steps':1,'cases':8,'rawRecordsExpected':24,'scope':'Private preparation stage only; no full sensor API qualification.'}
Path('/tmp/oba-spike8-parent-native-prereview-20261218.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
