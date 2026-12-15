from pathlib import Path
import shutil,json,hashlib,importlib.util,subprocess
R=Path('/tmp/oba-vpacc-native-production-20261215');C=Path('/tmp/oba-vpacc-r-catalog-context-20261215');O=Path('/tmp/oba-vpacc-r-catalog-proof-20261215');D=R/'docs/evidence/vpacc-r-catalog-20261215';G=D/'_generated';G.mkdir(parents=True,exist_ok=True);O.mkdir(exist_ok=True)
assert not C.exists();C.mkdir()
for name in ['packages/r','rules','spec','classifiers']:shutil.copytree(R/name,C/name)
(C/'conformance').mkdir()
for name in ['provenance.py','results.schema.json','aircx.py','economizer.py','vpacc.py']:
 if (R/'conformance'/name).is_file():shutil.copyfile(R/'conformance'/name,C/'conformance'/name)
for name in ['vpacc-rich-hand-contracts','vpacc-rich-supplement']:
 src=R/'docs/evidence'/name/'_generated';dst=C/'docs/evidence'/name/'_generated';dst.mkdir(parents=True)
 for p in src.rglob('*.json'):
  t=dst/p.relative_to(src);t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,t)
for name in ['vpacc.airflow.json','vpacc.zone-temperature.json','vpacc.reheat-differential.json']:
 t=G/'before'/name;t.parent.mkdir(exist_ok=True);shutil.copyfile(R/'packages/r/inst/cards'/name,t)
shutil.copyfile(R/'packages/r/inst/source-manifest.json',G/'before/source-manifest.json')
for name,source in [('current','/tmp/oba-econ-r-current-corrected-20261215'),('previous','/tmp/oba-econ-r-previous-final-20261215')]:
 (O/name).mkdir(exist_ok=True);shutil.copyfile(Path(source)/'image-build.log',O/name/'prior-pinned-image-build.log')
module=importlib.util.spec_from_file_location('r_provenance',R/'conformance/provenance.py');m=importlib.util.module_from_spec(module);module.loader.exec_module(m)
rows=[{'path':str(p.relative_to(C)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(C.rglob('*')) if p.is_file()]
(O/'initial-snapshot.json').write_text(json.dumps({'rootHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),'scope':'Isolated source snapshot for actual pinnedR catalogue/package acceptance; no kernel/capability edit.','pythonRCorpusDigest':m.corpus_digest(C,'r'),'inputs':rows},indent=2)+'\n');print(m.corpus_digest(C,'r'));print(len(rows),'snapshotfiles')
