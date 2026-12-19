"""Data-only first native context closure. No candidate imports or calls."""
import base64
import csv
import hashlib
import importlib.metadata as metadata
import json
import re
import shutil
from pathlib import Path
import sys

from packaging.markers import default_environment
from packaging.requirements import Requirement

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(sys.argv[1]);OUT.mkdir(exist_ok=False)
SITE=ROOT/'.venv/lib/python3.13/site-packages'

def canonical(name):return re.sub(r'[-_.]+','-',name).lower()

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def ledger(root):
    return {p.relative_to(root).as_posix():dict(bytes=p.stat().st_size,mode=p.stat().st_mode&0o777,
                sha256=digest(p)) for p in sorted(root.rglob('*')) if p.is_file()}

distributions={canonical(d.metadata['Name']):d for d in metadata.distributions(path=[str(SITE)])}
selected={};pending=['numpy','pandas','pydantic','jsonschema','rdflib','PyYAML','tzdata']
environment=default_environment();environment['extra']=''
while pending:
    name=canonical(pending.pop())
    if name in selected:continue
    dist=distributions[name];selected[name]=dist
    for raw in dist.requires or []:
        dependency=Requirement(raw)
        if dependency.marker is None or dependency.marker.evaluate(environment):
            assert canonical(dependency.name) in distributions,(name,str(dependency))
            installed=distributions[canonical(dependency.name)]
            assert installed.version in dependency.specifier,(name,str(dependency),installed.version)
            pending.append(dependency.name)

source=OUT/'source';package=source/'packages/python/src/open_building_analytics'
shutil.copytree(ROOT/'packages/python/src/open_building_analytics',package,
                ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
shutil.copytree(ROOT/'rules',source/'rules',ignore=shutil.ignore_patterns('__pycache__'))
(source/'spec').mkdir();shutil.copy2(ROOT/'spec/VERSION',source/'spec/VERSION')
# Context metadata is copied, never silently relabeled current Root integration.
for name in ['pyproject.toml','packages/python/pyproject.toml']:
    target=source/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
deps=OUT/'dependencies';deps.mkdir()
records=[];copied={}
for name,dist in sorted(selected.items()):
    record=next(f for f in dist.files if f.name=='RECORD' and '.dist-info' in str(f))
    record_path=Path(dist.locate_file(record)).resolve()
    for entry in csv.reader(record_path.read_text().splitlines()):
        relative,expected_hash,expected_size=entry
        if relative.startswith('../') or '__pycache__' in Path(relative).parts or relative.endswith('.pyc'):
            continue  # Executable wrappers/bytecode are not runtime library payload.
        original=SITE/relative
        assert original.is_file() and not original.is_symlink(),relative
        data=original.read_bytes()
        if expected_hash:
            algorithm,encoded=expected_hash.split('=',1);assert algorithm=='sha256'
            actual=base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('=')
            assert actual==encoded,(relative,'RECORD hash')
        else:
            assert original.resolve()==record_path,(relative,'unpinned payload')
        if expected_size:assert len(data)==int(expected_size)
        target=deps/relative;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():assert target.read_bytes()==data
        else:shutil.copy2(original,target)
        copied[relative]=dict(origin=str(original.resolve()),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    records.append(dict(name=dist.metadata['Name'],version=dist.version,record=record.as_posix(),
                        recordSha256=digest(record_path)))
(OUT/'source-MANIFEST.json').write_text(json.dumps(ledger(source),indent=2)+'\n')
(OUT/'dependency-MANIFEST.json').write_text(json.dumps(ledger(deps),indent=2)+'\n')
(OUT/'dependencies.json').write_text(json.dumps(dict(distributions=records,files=copied),indent=2)+'\n')
(OUT/'runtime.json').write_text(json.dumps(dict(executable=sys.executable,resolved=str(Path(sys.executable).resolve()),
    sha256=digest(Path(sys.executable).resolve()),version=sys.version,markerEnvironment=environment),indent=2)+'\n')
print(json.dumps(dict(sourceFiles=len(ledger(source)),dependencyFiles=len(copied),distributions=len(records),
                     scope='Existing project runtime copies; no source/candidate/science imports')))
