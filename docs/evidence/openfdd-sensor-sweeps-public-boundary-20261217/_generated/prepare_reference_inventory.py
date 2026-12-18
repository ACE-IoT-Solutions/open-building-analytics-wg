"""Offline static Git/AST inventory only; never import original/candidate modules.

No lazy fetching. Includes syntactic OpenFDD imports in all function bodies as
an intentionally broader source witness, not an asserted runtime import trace.
"""
from pathlib import Path
import ast
import hashlib
import json
import os
import subprocess

ROOT = Path(__file__).parent
PIN = '16b34032255f76fc4ff527c094c1b63f6f7085bd'
CACHE = '/tmp/oba-openfdd-source'
OUT = ROOT/'reference-source-closure'
OUT.mkdir(exist_ok=False)
ENV = dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_TERMINAL_PROMPT='0')
sha = lambda b:hashlib.sha256(b).hexdigest()
read = {}
missing = {}
modules = {}
external = set()
queue = ['open_fdd.rules.runner','open_fdd.rules.evidence','open_fdd.rules.sensor_sweep_catalog','open_fdd.analytics.weather_resolver','open_fdd.quality']

def blob(path):
    if path in read:return read[path]
    if path in missing:return None
    p=subprocess.run(['git','-C',CACHE,'show',PIN+':'+path],env=ENV,capture_output=True)
    if p.returncode:
        missing[path]=dict(exit=p.returncode,stderr=p.stderr.decode('utf-8','replace'))
        return None
    read[path]=p.stdout
    out=OUT/path;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(p.stdout)
    return p.stdout

def fetch_module(name):
    path=name.replace('.','/')+'.py'
    raw=blob(path)
    if raw is not None:return path,raw,False
    path=name.replace('.','/')+'/__init__.py'
    raw=blob(path)
    return (path,raw,True) if raw is not None else None

while queue:
    module=queue.pop(0)
    if module in modules:continue
    found=fetch_module(module)
    if found is None:
        modules[module]=dict(resolved=False)
        continue
    path,raw,package=found
    modules[module]=dict(resolved=True,path=path,sha256=sha(raw))
    parts=module.split('.')
    for i in range(1,len(parts)):
        parent='.'.join(parts[:i])
        if parent not in modules:queue.append(parent)
    tree=ast.parse(raw,filename=path)
    scope=module if package else module.rsplit('.',1)[0]
    for node in ast.walk(tree):
        names=[]
        if isinstance(node,ast.Import):names=[a.name for a in node.names]
        elif isinstance(node,ast.ImportFrom):
            if node.level:
                prefix=scope.split('.')
                prefix=prefix[:len(prefix)-node.level+1]
                name='.'.join(prefix+([node.module] if node.module else []))
            else:name=node.module or ''
            names=[name]
            # Only package members may be imported submodules. Function/class
            # symbols in ordinary modules are not asserted to be module paths.
            package_raw=blob(name.replace('.','/')+'/__init__.py') if name.startswith('open_fdd') else None
            if package_raw is not None:
                for a in node.names:
                    candidate=name+'.'+a.name
                    if a.name!='*' and fetch_module(candidate) is not None:names.append(candidate)
        for name in names:
            if name.startswith('open_fdd'):
                if name not in modules:queue.append(name)
            elif name:external.add(name.split('.')[0])
# Non-code resources are explicit, not guessed from an import succeeding.
resources=['VERSION','pyproject.toml','LICENSE','roles/openfdd-roles.json',
 'open_fdd/data/fdd-catalog.json','open_fdd/data/role_scales.json','open_fdd/data/role_map.json',
 'open_fdd/data/sensor_sweep_roles.json','open_fdd/data/sensor_sweep_limits.json',
 'sql/fdd/registry.yaml','sql/fdd/role_map.json','sql/fdd/tuning_catalog.json',
 'sql/fdd/runtime_defaults.json','sql/fdd/run_proof.json','sql/fdd/render_rule.py',
 'sql/fdd/postgres/postgres_helpers.sql']
resources += ['sql/fdd/postgres/rules/sv_'+n+'.sql' for n in ['range','flatline','spike','stale']]
for path in resources:blob(path)
ledger={path:dict(bytes=len(raw),sha256=sha(raw)) for path,raw in sorted(read.items())}
unresolved=[m for m,r in modules.items() if not r['resolved']]
required_missing=[p for p in resources if p not in read]
receipt=dict(pin=PIN,scope='offline source/Git/AST only; not a runnable/imported reference claim',environmentGuards={k:ENV[k] for k in ['GIT_NO_LAZY_FETCH','GIT_TERMINAL_PROMPT']},modules=modules,files=ledger,externalModuleRoots=sorted(external),unresolvedModules=unresolved,requiredMissingResources=required_missing,failedPathProbes=missing,completeStaticRequestedModules=not unresolved and not required_missing,actualImports=0,oracleCalls=0,nativeCalls=0)
(ROOT/'reference-source-closure-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(dict(sourceFiles=len(ledger),staticModules=len(modules),unresolved=unresolved,requiredMissing=required_missing,external=sorted(external)),indent=2))
