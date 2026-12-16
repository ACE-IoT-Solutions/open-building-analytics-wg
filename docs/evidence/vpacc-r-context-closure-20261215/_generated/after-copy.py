from pathlib import Path
import runpy,shutil,sys
root,context=map(Path,sys.argv[1:])
for name in ['packages/r','rules','spec','classifiers']:
    shutil.copytree(root/name,context/name)
(context/'conformance').mkdir()
for name in ['provenance.py','results.schema.json','aircx.py','economizer.py','vpacc.py']:
    if (root/'conformance'/name).is_file():
        shutil.copy2(root/'conformance'/name,context/'conformance'/name)
for name in ['vpacc-rich-hand-contracts','vpacc-rich-supplement']:
    source=root/'docs/evidence'/name/'_generated'
    if source.is_dir():
        shutil.copytree(source,context/'docs/evidence'/name/'_generated')
digest=runpy.run_path(str(root/'conformance/provenance.py'))['corpus_digest']
if digest(root,'r') != digest(context,'r'):
    raise RuntimeError('Isolated R context omits or changes conformance inputs')
