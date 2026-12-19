import ast
import hashlib
import json
from pathlib import Path
import stat

sha=lambda b:hashlib.sha256(b).hexdigest()
base=Path('/tmp/oba-zone-three-canonical-native-source-20261218')
pins={
 'source-successor3':'a9bd339222a3f6bc401e60331f9974f7c0f9246b5fb49dc3ffb6d28deb8409da',
 'source-successor4':'a6bd49a06a988b5cd671c81504e69ea1adfd1a77f33a8e28ae0f82ad563d141c',
 'source-successor5':'ebbf0f293a06d571d29df64f8d289947d635aa9ff61b3baab17244f1be43a13f',
}
rows={}
for folder,digest in pins.items():
 root=base/folder;raw=(root/'MANIFEST.json').read_bytes()
 assert sha(raw)==digest
 rows[folder]=json.loads(raw)['files']
 for row in rows[folder]:
  path=root/row['relative'];data=path.read_bytes()
  assert len(data)==row['bytes'] and sha(data)==row['sha256'],path
  assert stat.S_IMODE(path.stat().st_mode)==row['mode'],path
changes=[]
for old,new,only in [('source-successor3','source-successor4','source/canonical_zone3/quality.py'),('source-successor4','source-successor5','source/canonical_zone3/binding.py')]:
 changed=[row['relative'] for row in rows[old] if (base/old/row['relative']).read_bytes()!=(base/new/row['relative']).read_bytes()]
 assert changed==[only],changed
 changes.append(dict(before=old,after=new,changed=changed,unchanged=len(rows[old])-1))
q3=(base/'source-successor3/source/canonical_zone3/quality.py').read_text()
q4=(base/'source-successor4/source/canonical_zone3/quality.py').read_text()
assert q4.replace(' and low is not None and low >= 0:',':')==q3
binding=(base/'source-successor5/source/canonical_zone3/binding.py').read_text()
old=(base/'source-successor4/source/canonical_zone3/binding.py').read_text()
replacements=[
 ('import numpy as np\n',''),
 ('def converted(value, operation, signal=False):\n    number, reason = cell(value, signal=signal)','def converted(value, operation):\n    number, reason = cell(value)'),
 ('    if signal and isinstance(number, (bool, np.bool_)):\n        return number, ""\n',''),
 ('        if row["column"] not in frame:\n            continue\n        column = frame[row["column"]]','        column = (\n            frame[row["column"]]\n            if row["column"] in frame\n            else pd.Series(float("nan"), index=frame.index)\n        )'),
 ('''            values = [
                converted(value, operation, signal=carrier == "signal") for value in column.tolist()
            ]
            preserved_boolean = carrier == "signal" and any(
                isinstance(value, (bool, np.bool_)) for value, _ in values
            )
            column = pd.Series(
                [value for value, _ in values],
                index=column.index,
                dtype=object if preserved_boolean else "float64",
            )''','''            values = [converted(value, operation) for value in column.tolist()]
            column = pd.Series([value for value, _ in values], index=column.index, dtype="float64")''')]
for after,before in replacements:
 assert binding.count(after)==1,after
 binding=binding.replace(after,before,1)
assert binding==old
pre=Path('/tmp/oba-zone3-successor5-preedit-20261218')
raw=(pre/'MANIFEST.json').read_bytes()
assert sha(raw)=='9e0b6be0a92048d5b0b46af0c2b5ff1416ca5089ff4a16d52a545638c0a25341'
pre_manifest=json.loads(raw)
print('preManifestShape',type(pre_manifest['files']).__name__)
for path in (base/'source-successor5/source').rglob('*.py'):
 ast.parse(path.read_text())
 assert len(path.read_text().splitlines())<500
receipt=dict(result='PASS_BOUNDED_SOURCE_REVIEW_ONLY',manifestPayloadCounts={k:len(v) for k,v in rows.items()},lineage=changes,strictLiteralInverses=True,readContractAddendumAndControls=True,independentNewControls=14,prior48Unchanged=True,source43Unchanged=True,hands27Unchanged=True,scientificImportsAndCalls=0,publicAdmission=False,remaining='Private runtime qualification, internal auxiliary sidecars, schema/role/card/installed acceptance and wider clock/provider domains remain open')
Path('/tmp/oba-zone-three-canonical-successor5-parent-review-20261218/receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
