import hashlib,json,stat
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
pre=Path('/tmp/oba-zone3-successor5-preedit-20261218')
copy=Path('/tmp/oba-zone-three-canonical-native-source-20261218/source-successor5/controls/source5-before-edit')
for rel,row in json.loads((pre/'MANIFEST.json').read_bytes())['files'].items():
 p=pre/rel;b=p.read_bytes()
 assert len(b)==row['bytes'] and sha(b)==row['sha256']
 assert stat.S_IMODE(p.stat().st_mode)==row['mode']
 assert b==(copy/rel).read_bytes()
assert (pre/'MANIFEST.json').read_bytes()==(copy/'MANIFEST.json').read_bytes()
before=json.loads((pre/'BEFORE-SOURCE.json').read_bytes())
for row in before['inputs']:
 b=Path(row['path']).read_bytes()
 assert len(b)==row['bytes'] and sha(b)==row['sha256']
absence=json.loads((pre/'ABSENCE-HAND5.json').read_bytes())['cases']
for case in absence:
 row=case['wholeBodyReference'];raw=Path(row['authorityPath']).read_bytes()
 assert sha(raw)==row['authoritySha256']
 actual=next(c for c in json.loads(raw)['cases'] if c['id']==row['caseId'])
 assert sha(json.dumps(actual,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())==row['caseCanonicalJSONSha256']
 assert set(case['effective']) | set(case['missing']) == set(case['bindings'])
 assert not set(case['effective']) & set(case['missing'])
 assert case['expectedCarrierKeys']==case['bindings']==case['expectedRoleUnitKeys']
signal=json.loads((pre/'SIGNAL-VARIANT-HAND9.json').read_bytes())['cases']
assert len(signal)==9 and len(absence)==5
assert signal[0]['expectedEffective'][0]['binary64Bits']=='3fe0000000000000'
assert signal[0]['expectedEffective'][1]['binary64Bits']=='8000000000000000'
assert signal[-1]['expectedEffective'][0]['binary64Bits']=='3fa999999999999a'
assert signal[-1]['expectedLaterStrictGtPoint05']==[False]
receipt={'result':'PASS_PREFROZEN_CONTROL_CUSTODY','preeditFiles':len(json.loads((pre/'MANIFEST.json').read_bytes())['files']),'beforeSourcePins':len(before['inputs']),'exactPriorWholeBodyRefs':5,'newTypedControls':9,'noExpectedRewrites':True,'calls':0}
Path('/tmp/oba-zone-three-canonical-successor5-parent-review-20261218/control-custody-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
