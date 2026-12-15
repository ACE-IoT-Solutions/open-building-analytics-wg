from pathlib import Path
import subprocess,shutil,tempfile
root=Path('/tmp/oba-aircx-current-adoption-20261215');context=Path(tempfile.mkdtemp(prefix='oba-aircx-r-meta-check-'))
receipt=Path('/tmp/oba-aircx-current-r-metadata-20261215')
for name in ['packages/r','rules','spec','classifiers']:shutil.copytree(root/name,context/name)
(context/'conformance').mkdir()
for name in ['provenance.py','results.schema.json']:shutil.copy2(root/'conformance'/name,context/'conformance'/name)
name='oba-aircx-current-r-metadata-20261215'
try:
 subprocess.run(['podman','create','--name',name,'--cpus=2','--memory=3g','--network=none','localhost/oba-aircx-current-r-metadata-20261215','sleep','infinity'],check=True,stdout=subprocess.DEVNULL)
 subprocess.run(['podman','start',name],check=True,stdout=subprocess.DEVNULL)
 subprocess.run(['podman','cp',str(context)+'/.',name+':/oba/'],check=True)
 for filename,cmd in [('sync.log',['Rscript','/oba/packages/r/tools/sync-cards.R','/oba']),('catalog-tests.log',['Rscript','-e','pkgload::load_all("/oba/packages/r"); testthat::test_file("/oba/packages/r/tests/testthat/test-catalog.R", stop_on_failure=TRUE)'])]:
  with (receipt/filename).open('w') as f:subprocess.run(['podman','exec',name,*cmd],check=True,stdout=f,stderr=subprocess.STDOUT)
 subprocess.run(['podman','cp',name+':/oba/packages/r/inst/cards/.',str(root/'packages/r/inst/cards')],check=True)
 subprocess.run(['podman','cp',name+':/oba/packages/r/inst/source-manifest.json',str(root/'packages/r/inst/source-manifest.json')],check=True)
 print('Actual current R sync+catalog metadata tests pass; copied only104-card mirror/source custody')
finally:
 subprocess.run(['podman','rm','--force',name],stdout=subprocess.DEVNULL)
 shutil.rmtree(context)
