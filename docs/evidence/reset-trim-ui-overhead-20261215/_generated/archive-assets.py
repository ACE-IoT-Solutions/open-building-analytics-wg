from pathlib import Path
import gzip,json,hashlib,subprocess
from urllib.parse import urlsplit
root=Path('/tmp/oba-reset-trim-ui-overhead-20261215');proof=Path('/tmp/oba-reset-trim-ui-overhead-proof-20261215');sha=lambda b:hashlib.sha256(b).hexdigest()
def archive(label):
 out=proof/label;out.mkdir(exist_ok=True);files=[root/'web/dist/index.html']
 for pattern in ['index-*.js','index-*.css','index-*.js.map','resetTrim.worker-*','oba_wasm_bg-*.wasm','rule-openfdd.reset-1-*','rule-openfdd.trim-1-*']:files.extend((root/'web/dist/assets').glob(pattern))
 inventory={}
 for p in sorted(set(files)):
  raw=p.read_bytes();target=out/(p.name+'.gz');target.write_bytes(gzip.compress(raw,mtime=0));inventory[str(p.relative_to(root/'web/dist'))]={'sha256':sha(raw),'bytes':len(raw),'archive':target.name,'archiveSha256':sha(target.read_bytes())}
 (out/'inventory.json').write_text(json.dumps(inventory,indent=2)+'\n');return inventory
archive('candidate-built-assets')
paths=[root/'web/src/components/ResetTrimWorkspace.vue',root/'web/src/components/ResetTrimResults.vue'];saved={p:p.read_bytes() for p in paths}
try:
 for p in paths:p.write_bytes(subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(root))],cwd=root))
 with (proof/'build-baseline-reconstruction.log').open('wb') as log:subprocess.run(['npx','vite','build','--sourcemap'],cwd=root/'web',stdout=log,stderr=subprocess.STDOUT,check=True)
 expected={Path(urlsplit(n['callFrame']['url']).path).name for n in json.loads((proof/'baseline-first/main.cpuprofile').read_text())['nodes'] if n['callFrame']['url'].startswith('http://127.0.0.1:4259/assets/')}
 for name in expected:assert (root/'web/dist/assets'/name).is_file(),name
 inventory=archive('baseline-reconstructed-assets');(proof/'baseline-reconstruction.json').write_text(json.dumps({'qualification':'asset reconstruction only; original first trace and phase captures untouched','sourceHead':'1b462cd39f0bc5041fada81cac225599f15d6100','allProfileAssetNamesMatch':True,'profileAssetNames':sorted(expected)},indent=2)+'\n')
finally:
 for p,data in saved.items():p.write_bytes(data)
with (proof/'build-candidate-restored.log').open('wb') as log:subprocess.run(['npx','vite','build','--sourcemap'],cwd=root/'web',stdout=log,stderr=subprocess.STDOUT,check=True)
print('Archived candidate assets and reproducible baseline assets matching every original profile URL; restored candidate source/build.')
