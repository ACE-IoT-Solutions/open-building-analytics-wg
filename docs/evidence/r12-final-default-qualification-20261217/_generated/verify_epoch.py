from pathlib import Path,PurePosixPath
import sys,json,hashlib,tarfile
O=Path(__file__).parent;v=sys.argv[1];want=json.loads((O/'source-before.json').read_bytes())['files'];sha=lambda b:hashlib.sha256(b).hexdigest();found={};installed={};exports={};aliases=[]
with tarfile.open(O/(v+'-all-outputs.tar.gz'))as t:
 for m in t:
  n=PurePosixPath(m.name);assert not n.is_absolute()and '..'not in n.parts
  name=n.as_posix()
  if m.isdir():continue
  if not m.isfile():aliases.append({'path':name,'type':str(m.type),'link':m.linkname});continue
  f=t.extractfile(m);h=hashlib.sha256();data=[]
  keep=name in ['normal97-first.json','normal97-actuals-first.json','source/openbuildinganalytics.Rcheck/00check.log','source/openbuildinganalytics.Rcheck/tests/testthat.Rout','source/openbuildinganalytics_0.1.0.tar.gz']or name.startswith('installed/openbuildinganalytics/doc/')
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b)
   if keep:data.append(b)
  if name.startswith('source/')and name[7:]in want:assert name[7:]not in found;found[name[7:]]=h.hexdigest()
  if name.startswith('installed/openbuildinganalytics/'):installed[name.removeprefix('installed/openbuildinganalytics/')]=h.hexdigest()
  if keep:exports[name]=b''.join(data)
assert found==want,(len(found),len(want))
before={}
for line in(O/(v+'-installed-before-normal.stdout')).read_text().splitlines():
 h,n=line.split(None,1);before[n.strip().removeprefix('./')]=h
assert before==installed
for name,b in exports.items():
 if name.startswith('installed/openbuildinganalytics/doc/'):dest=O/(v+'-installed/doc')/name.removeprefix('installed/openbuildinganalytics/doc/')
 elif name=='normal97-first.json':dest=O/(v+'-normal97-report.json')
 elif name=='source/openbuildinganalytics_0.1.0.tar.gz':dest=O/(v+'-used-default.tar.gz')
 elif name.endswith('00check.log'):dest=O/(v+'-00check.log')
 elif name.endswith('testthat.Rout'):dest=O/(v+'-testthat-first.Rout')
 else:dest=O/(v+'-'+name)
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():assert dest.read_bytes()==b
 else:dest.write_bytes(b)
log=exports['source/openbuildinganalytics.Rcheck/00check.log'].decode();assert 'Status: OK'in log
r={'scope':'Saved raw work archive original16111source hashes and installed before/after fullfile hashes; no native calls','version':v,'sourceFilesExact':len(found),'installedFilesExact':len(installed),'checkStatus':'OK','rawArchiveAliasesNotExtracted':aliases,'archiveSha256':sha((O/(v+'-all-outputs.tar.gz')).read_bytes())}
(O/(v+'-epoch-post-receipt.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k!='rawArchiveAliasesNotExtracted'}))
