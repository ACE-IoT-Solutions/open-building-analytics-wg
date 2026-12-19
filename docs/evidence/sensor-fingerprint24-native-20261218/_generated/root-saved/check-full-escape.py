import hashlib,json
from pathlib import Path
old=Path('/tmp/oba-sensor-remaining98-source-precall-20261218/MANIFEST.json')
c=next(c for c in json.loads(old.read_bytes())['cases'] if c['caseId']=='additional80/range-params-confirm-null')
pin=c['files']['expected'];raw=Path(pin['path']).read_bytes()
assert hashlib.sha256(raw).hexdigest()==pin['sha256']=='900340df88b49daf0975019e2bf383bc51e9eac08f21485188722f7f2a78550d'
actual=Path('/tmp/oba-sensor-fingerprint24-native-tests-precall-20261218/first/sensor-fingerprint-twenty-four/stdout')
rows=[json.loads(l.split('\t',1)[1]) for l in actual.read_text().splitlines() if l.startswith('OBA_SENSOR_FINGERPRINT_ACTUAL\t')]
r=next(r for r in rows if r['phase']=='escape')
def decode(t):
 if t['kind']=='String':return t['value']
 assert t['kind']=='Object';entries=t['entries'];assert len({e['key'] for e in entries})==len(entries)
 return {e['key']:decode(e['value']) for e in entries}
assert decode(r['actual']['completeEnvelope'])==json.loads(raw)
receipt={'result':'PASS_FULL_ORIGINAL_ATOMIC_ESCAPE_ENVELOPE','case':r['caseId'],'referenceExpectedSha256':pin['sha256'],'fullProfilePolicyAndSourceRefusalFieldsEqual':True,'nativeOrSourceCalls':0}
Path('/tmp/oba-sensor-fingerprint24-parent-saved-review-20261218/full-escape-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
