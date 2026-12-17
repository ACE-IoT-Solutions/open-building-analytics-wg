import json,subprocess,tarfile
from pathlib import Path
base=Path(__file__).parent
repo=base/'positive-source'
site=base/'positive-python-env/lib/python3.13/site-packages'
owned=repo/'.venv-owned-missing/lib/python3.13/site-packages'
owned.mkdir(parents=True)
subprocess.run(['cp','-cR',str(site/'open_building_analytics'),str(owned/'open_building_analytics')],check=True)
module=owned/'open_building_analytics/condenser_water'
(module/'bundle').rename(module/'bundle-held-out-original')
code='''import sys,json\nsys.path.insert(0,sys.argv[1])\nimport open_building_analytics.condenser_water as a\ntry:a.evaluate_exact('unknown',object())\nexcept a.CondenserWaterError as e:\n assert e.code=='profile_unavailable'\n print(json.dumps({'module':a.__file__,'actual':e.wire('unknown')}))\nelse:raise AssertionError('borrowed ancestor checkout')\n'''
p=subprocess.run([str(base/'positive-python-env/bin/python'),'-I','-c',code,str(owned)],capture_output=True,text=True)
(base/'nested-installed-missing-first.stdout').write_text(p.stdout)
(base/'nested-installed-missing-first.stderr').write_text(p.stderr)
assert p.returncode==0
nested=repo/'owned-nested-sdist'
with tarfile.open(next((base/'positive-python-dist').glob('*.tar.gz'))) as t:t.extractall(nested,filter='data')
sdist=nested/'open_building_analytics-0.1.0'
contract=json.loads((sdist/'src/open_building_analytics/condenser_water/source/_generated/contract.json').read_bytes())
index=json.loads((sdist/'src/open_building_analytics/condenser_water/source/_generated/authority-index.json').read_bytes())
item=next(r for r in index['files'] if r['path'].endswith('/fault/expected.json'))
target=sdist/'bundled-condenser-water'/item['path']
target.rename(target.with_suffix('.held-out-original'))
with (base/'nested-sdist-missing-first.log').open('wb') as log:
 p=subprocess.run(['uv','build','--wheel','--out-dir',str(nested/'dist'),str(sdist)],stdout=log,stderr=subprocess.STDOUT)
assert p.returncode!=0,'Missing own sdist authority borrowed ancestor checkout'
(base/'nested-controls-first.json').write_text(json.dumps({'installedMissingBundleExit':0,'sdistMissingOwnAuthorityExit':p.returncode,'missingRef':item,'scope':'real nested installed package and extracted sdist; no scientific calls'},indent=2)+'\n')
print('PASS both nested closure negatives')
