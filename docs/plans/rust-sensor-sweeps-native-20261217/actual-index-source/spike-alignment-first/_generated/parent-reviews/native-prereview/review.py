import hashlib,json
from pathlib import Path
p=Path('/tmp/oba-sensor-spike-alignment-native-tests-precall-20261218')
c=Path('/tmp/oba-sensor-spike-alignment-message-successor-precall-20261218')
h=lambda b:hashlib.sha256(b).hexdigest()
raw=(p/'launch-before.json').read_bytes();assert h(raw)=='f94c62033f388447993b3710c8bf0ac6466df44c8636445ffafe68dc52026fbd'
v=json.loads(raw);assert h((p/'run_reviewed.py').read_bytes())=='bcf483a155e47bfc4b78184af016b307bf12c12eb087c7e775dbeaa1b37eb717'
for name,sha in v['pins'].items():assert h((p/name).read_bytes())==sha,name
assert len(v['steps'])==1
step=v['steps'][0];assert step['argv'][1:]==['--exact',step['testName'],'--nocapture','--test-threads=1']
assert step['testName'].endswith('datetime_alignment_controls::eleven_frozen_datetime_alignment_results_with_complete_raw_capture')
assert len(step['expectedCasePhases'])==33
assert not (p/'first').exists()
binaries=json.loads((p/'binary-runtime.json').read_bytes())
for key in ['emitted','executionCopy']:
 r=binaries[key];a=Path(r['path']);assert not a.is_symlink()
 assert h(a.read_bytes())==r['sha256']=='a8afc271ca0ad7526d38f543d554dda9386925558948a242ba6514ae2cbf6b03'
 assert a.stat().st_size==r['bytes']==23509784
 assert a.stat().st_mode&0o777==r['mode']==0o755
compiles={}
for phase,expected in [('lib-check','d2451320b894157f491ee3000a8fbf0bab9dea686ffc6ed77c05e03d56dc70ab'),('test-no-run','7192a626c61eb499ffd5c11b6067e969983a48c6902a76f6125bfe19abe28708')]:
 d=c/phase/'first';assert json.loads((d/'exit.json').read_bytes())=={'exitCode':0}
 assert all(json.loads((d/'post-custody.json').read_bytes()).values())
 raw=(d/'stdout').read_bytes();assert h(raw)==expected
 rows=[json.loads(line) for line in raw.splitlines() if line.startswith(b'{')]
 assert not [x for x in rows if x.get('reason')=='compiler-message' and x['message']['level']=='error']
 assert rows[-1]['reason']=='build-finished' and rows[-1]['success']
 compiles[phase]={'stdoutSha':h(raw),'messages':len(rows),'success':True}
receipt={'status':'CLEAR','compiles':compiles,'binarySha':binaries['executionCopy']['sha256'],'steps':1,'cases':11,'rawRecordsExpected':33,'scope':'Private alignment dependency only; no full sensor API qualification.'}
Path('/tmp/oba-spike-alignment-native-parent-prereview-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
