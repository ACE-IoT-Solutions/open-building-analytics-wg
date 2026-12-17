import json,os,subprocess,tarfile
from pathlib import Path
base=Path(__file__).parent
results=[]
def run(args,folder,name,**kw):
    with (folder/(name+'.log')).open('wb') as log:
        p=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,**kw)
    results.append(dict(name=name,cwd=str(kw.get('cwd','')),command=args,exit=p.returncode))
    return p.returncode
for kind in ('bad-card','bad-profile','missing-authority','stale-authority'):
    f=base/'negative-python'/kind
    code=run(['uv','build','--sdist','--out-dir',str(f/'dist'),'packages/python'],f,'sdist-first',cwd=f/'source')
    if kind in ('missing-authority','stale-authority'):
        assert code!=0,(kind,'missing/stale closure built unexpectedly')
        continue
    assert code==0,kind
    with tarfile.open(next((f/'dist').glob('*.tar.gz'))) as t:t.extractall(f/'sdist',filter='data')
    assert run(['uv','build','--wheel','--out-dir',str(f/'dist'),str(f/'sdist/open_building_analytics-0.1.0')],f,'wheel-first')==0
    assert run(['uv','venv','--python','3.13',str(f/'env')],f,'env-first')==0
    assert run(['uv','pip','install','--offline','--python',str(f/'env/bin/python'),str(next((f/'dist').glob('*.whl')))],f,'install-first')==0
    code="""import json\nimport open_building_analytics.condenser_water as a\nclass Poison:\n def __str__(self):raise AssertionError('payload read')\nrows=[]\nfor selector in [*a.RULES,'unknown',None,Poison()]:\n try:a.evaluate_exact(selector,Poison())\n except a.CondenserWaterError as e:\n  assert (e.code,e.path)==('profile_unavailable','')\n  rows.append(e.wire(selector))\n else:raise AssertionError('gate accepted')\nprint(json.dumps({'module':a.__file__,'controls':rows}))\n"""
    assert run([str(f/'env/bin/python'),'-I','-c',code],f,'actual-default-first')==0
(base/'negative-python/first-results.json').write_text(json.dumps(results,indent=2)+'\n')
print('PASS all four physical variant outcomes')
