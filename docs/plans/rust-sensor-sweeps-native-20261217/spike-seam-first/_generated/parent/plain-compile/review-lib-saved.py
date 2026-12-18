from pathlib import Path
import json,hashlib,importlib.util
B=Path('/tmp/oba-sensor-spike-seam-plain1-verification-precall-20261218');D=B/'lib-check/first'
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert j(D/'exit.json')=={'exitCode':0}
assert sha(D/'stdout')=='7f0e94a1b932d2bfa071b4d8e8c676c228a5f07888f6f95db87c288d732c8f9b'
rows=[json.loads(l) for l in (D/'stdout').read_text().splitlines()]
a=[r for r in rows if r['reason']=='compiler-artifact']; m=[r for r in rows if r['reason']=='compiler-message']
assert len(a)==62 and not any(r.get('executable') for r in a) and not any(r['profile']['test'] for r in a)
assert sum(r['message']['level']=='warning' for r in m)==379 and not any(r['message']['level']=='error' for r in m)
assert [r for r in rows if r['reason']=='build-finished']==[{'reason':'build-finished','success':True}]
assert len(j(D/'post-custody.json'))==5 and all(x is True for x in j(D/'post-custody.json').values())
p=j(B/'lib-check/launch-before.json');assert j(D/'process.json')['argv']==p['argv']
spec=importlib.util.spec_from_file_location('static_custody',B/'custody.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
for method,name in [('source','source-inputs.json'),('dependencies','dependency-inputs.json'),('protected','protected-inputs.json')]:assert getattr(module,method)()==j(B/'lib-check'/name)
assert module.runtime_inventory(p['runtimeDescription'])==j(B/'lib-check/runtime-inputs.json')
r={'scope':'Saved library compile result only; no native test execution','exit':0,'rawStdoutSha256':sha(D/'stdout'),'artifacts':62,'warnings':379,'errors':0,'executables':0,'tests':0,'allFivePostGuardsAndCurrentInventories':True}
(Path(__file__).parent/'lib-saved-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
