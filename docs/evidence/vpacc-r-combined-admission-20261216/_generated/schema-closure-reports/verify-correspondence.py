from pathlib import Path
import json,hashlib
root=Path(__file__).parent;source=root/'source'
raw=(source/'spec/rule-card.schema.json').read_bytes();canonical=json.dumps(json.loads(raw),sort_keys=True,separators=(',',':')).encode()
assert hashlib.sha256(canonical).hexdigest()=='85e3c8e92647e95f795272e216351ba4ab665ff1decc97d60d28c9a7bf1fd778'
old=Path('/tmp/oba-vpacc-r-combined-admission-20261216/source-corrected')
manifest=json.loads((source/'packages/r/inst/source-manifest.json').read_bytes());prior=json.loads((old/'packages/r/inst/source-manifest.json').read_bytes())
assert manifest==prior and len(manifest['functions'])==257
assert (source/'packages/r/NAMESPACE').read_bytes()==(old/'packages/r/NAMESPACE').read_bytes()
assert all((source/name).read_bytes()==(old/name).read_bytes() for name in manifest['files'])
with (root/'package-correspondence.json').open('x') as output:json.dump({'status':'PASS','frozenSource':'4768b057e694211f5f1876da29a6e687ad2a3690','checkoutMerge':'c3ae26a0aabd66ffe6432d9e980dee5a47a96390','schemaRawSha256':hashlib.sha256(raw).hexdigest(),'schemaCanonicalSha256':hashlib.sha256(canonical).hexdigest(),'exactManifestFiles':len(manifest['files']),'functions':257,'allManifestSourceBytesAndNamespaceEqualPreviouslyQualifiedInstalledContexts':True,'scope':'Source-only closure, actual namespace gates follow before ordinary reports; no package build/fullquality replay'},output,indent=2);output.write('\n')
print('Actual schema canonical pin/package321sourcefile/namespace/257function closure PASS')
