from pathlib import Path
import shutil,json,hashlib,subprocess,csv
r=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg');d=r/'packages/r/inst/extdata/lbnl-sdahu';d.mkdir(parents=True)
root='web/public/datasets/lbnl-sdahu/';names=['manifest.json','README.md','fault-raw-source-slice.csv','baseline-raw-source-slice.csv','fault-plot-observations.csv','baseline-plot-observations.csv'];files={}
for name in names:
 source=r/root/name;assert source.read_bytes()==subprocess.check_output(['git','show','eb509fa0:'+root+name],cwd=r);shutil.copy2(source,d/name);files[name]={'sourcePath':root+name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'bytes':source.stat().st_size}
manifest=json.loads((d/'manifest.json').read_bytes())
for name,pin in manifest['artifacts'].items():assert files[name]['sha256']==pin
for name in ['fault-plot-observations.csv','baseline-plot-observations.csv']:
 with(d/name).open(newline='')as f:rows=list(csv.DictReader(f));assert len(rows)==240
fixture=d/'independent-fc13-fault';fixture.mkdir()
for name in ['case.json','input.csv','expected.json']:
 source=r/'rules/g36.mzvav/fc13/vectors/fault'/name;shutil.copy2(source,fixture/name);n='independent-fc13-fault/'+name;files[n]={'sourcePath':source.relative_to(r).as_posix(),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'bytes':source.stat().st_size}
answer={'formatVersion':1,'sourceGitRef':subprocess.check_output(['git','rev-parse','eb509fa0'],cwd=r).decode().strip(),'sourceKind':'Pinned observational simulation crop, not field telemetry or detector oracle','files':files,'lbnlRowsEach':240,'independentNativeExample':'Original g36.mzvav.fc13/fault hand vector; separate from LBNL; no new expected output','assessmentMissing':['qualified UTC clock','supported operating-state evidence including relevant command/endpoint bindings','latest actual mode-change evidence for all served groups'],'nativeLbnlEvaluation':False,'newFaultLabels':False,'license':'LBNL/PNNL CC BY4.0; original OBA hand vector existing provenance'}
raw=json.dumps(answer,indent=2).encode()+b'\n';(d/'provenance.json').write_bytes(raw);print(hashlib.sha256(raw).hexdigest())
