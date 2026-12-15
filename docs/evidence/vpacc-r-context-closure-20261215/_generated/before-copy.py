from pathlib import Path
import shutil,sys
root,context=map(Path,sys.argv[1:])
for name in ['packages/r','rules','spec','classifiers']:
    shutil.copytree(root/name,context/name)
(context/'conformance').mkdir()
for name in ['provenance.py','results.schema.json','aircx.py','economizer.py']:
    if (root/'conformance'/name).is_file():
        shutil.copy2(root/'conformance'/name,context/'conformance'/name)
